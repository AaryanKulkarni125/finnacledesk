"""FinnacleDesk's MCP server, built with FastMCP.

Each @mcp.tool() function becomes a tool the AI model can ask for. The model sees
the tool's name, its description (the docstring) and its inputs (the parameters),
so write the description for the model: what the tool returns, and in what format.
"""

import csv
import json
import logging
from pathlib import Path
from typing import Annotated

from dotenv import load_dotenv
from mcp.server.fastmcp import Context, FastMCP
from pydantic import BaseModel, Field

import handbook_search

load_dotenv()  # this server runs in its own process, so it loads .env itself
logger = logging.getLogger(__name__)

mcp = FastMCP("finnacle")


def asker_id_from(ctx: Context) -> str | None:
    """Who is asking. The desk puts it in the request's _meta; the model never sees it.

    _meta is an object, not a dictionary, so read it with getattr().
    """
    return getattr(ctx.request_context.meta, "asker_id", None)


class SearchHandbookInput(BaseModel):
    """The checked input of search_handbook."""
    question: str = Field(min_length=1, max_length=500)


@mcp.tool()
def search_handbook(
    question: Annotated[str, Field(min_length=1, max_length=500,
                                   description="The Finance policy question, as plain text of 1 to 500 characters.")],
    ctx: Context,
) -> str:
    """Search the FinWorks Finance Policy handbook.

    Input: question, plain text of 1 to 500 characters, for example "What is the meal limit for Grade 3?".
    Returns: a JSON list of up to 5 passages, best match first. Each passage has rule_id
    (for example FIN-001), title, text, source, and score (0 to 1). Cite rule IDs only from these passages.
    """
    logger.info("search_handbook called by %s", asker_id_from(ctx))
    checked = SearchHandbookInput(question=question)
    return json.dumps(handbook_search.search(checked.question), ensure_ascii=False)


# Module 3a: add the get_my_expense_claims tool below this line.


class GetMyExpenseClaimsInput(BaseModel):
    """The checked input of get_my_expense_claims. This tool takes no arguments."""
    pass


@mcp.tool()
def get_my_expense_claims(ctx: Context) -> str:
    """Get the expense claims for the employee who is asking.

    Takes no input; automatically retrieves claims for the authenticated employee.

    Returns: a JSON list of expense claim objects, newest first (sorted by submission date).
    Each claim has these fields:
    - claim_id: string (e.g. "EXP-0033")
    - employee_id: string (e.g. "E017")
    - expense_date: string in YYYY-MM-DD format (the date the expense occurred)
    - vendor: string (the merchant or service provider)
    - category: string (e.g. "meal", "local_conveyance", "client_entertainment")
    - amount: number in rupees (e.g. 650 for ₹650)
    - status: string (e.g. "approved", "pending", "rejected")
    - submitted_on: string in YYYY-MM-DD format (when the claim was submitted)
    - decided_by: string (who approved/rejected it, or empty if pending)
    """
    # Step 4: Read and validate the asker
    asker = asker_id_from(ctx)
    if asker is None:
        raise ValueError("Cannot retrieve claims: no asker identified in request")
    
    logger.info("get_my_expense_claims called by %s", asker)
    
    # Step 5: Read the CSV file
    csv_path = Path(__file__).parent.parent / "data" / "expense_claims.csv"
    with open(csv_path, encoding="utf-8") as f:
        all_claims = list(csv.DictReader(f))
    
    # Step 6: Filter claims for the asker
    my_claims = [claim for claim in all_claims if claim["employee_id"] == asker]
    
    # Step 7: Sort claims newest first
    my_claims.sort(key=lambda c: c["submitted_on"], reverse=True)
    
    # Step 8: Convert amounts to numbers
    for claim in my_claims:
        claim["amount"] = int(claim["amount"])
    
    # Step 9: Log and return the result
    logger.info("get_my_expense_claims returned %d claim(s) for %s", len(my_claims), asker)
    return json.dumps(my_claims, ensure_ascii=False)
