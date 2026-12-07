"""Module 4 demo: every snippet from the module (tools, structured output, annotations, resources, prompts, stateful basket) in one runnable server.
Run: python primitives_demo_server.py   (stdio)"""
from typing import Annotated, Literal

from pydantic import BaseModel, Field

from mcp.server import MCPServer
from mcp.types import ToolAnnotations

mcp = MCPServer("catalog")

class Product(BaseModel):  # drives outputSchema
  id: int = Field(description="Stable product identifier")
  name: str = Field(description="Display name")
  price_inr: float = Field(description="Unit price in INR, excluding GST")

@mcp.tool(
  name="search_products",
  title="Search Products",
  annotations=ToolAnnotations(
    read_only_hint=True,
    destructive_hint=False,
    idempotent_hint=True,
    open_world_hint=False,
  ),
)
def search_products(
  # inputSchema
  query: Annotated[str, Field(description="Free-text keywords over name and description.", min_length=2, max_length=100)],
  category: Annotated[Literal["books", "electronics", "grocery"] | None, Field(description="Restrict to one category. Omit to search all.")] = None,
  limit: Annotated[int, Field(description="Maximum rows returned.", ge=1, le=50)] = 10,
) -> list[Product]:  # <- outputSchema
  """Search the product catalogue by free-text keyword.

  Use when the user describes a product in words.
  Do NOT use when you already have a product ID - call get_product instead.
  """ 		# <- description
  return [Product(id=1, name="Clean Code", price_inr=499.0)]



@mcp.tool()
def find_products(
  query: Annotated[str, Field(
    description="Free-text keywords, 2-100 chars. Do not include category names here.",
    min_length=2, max_length=100)],
  category: Annotated[Literal["books", "electronics", "grocery"] | None, Field(
    description="Restrict to one category. Omit to search all categories.")] = None,
  max_price: Annotated[float | None, Field(
    description="Upper price bound in INR, excluding GST.", gt=0)] = None,
  limit: Annotated[int, Field(
    description="Maximum rows returned.", ge=1, le=50)] = 10,
) -> list[dict]:
  """Search the product catalogue by free-text keyword."""
  return [{"name": "Clean Code", "price_inr": 499.0}]


class Product2(BaseModel):
    id: int
    name: str
    price_inr: float
    in_stock: bool

@mcp.tool()
def get_product(product_id: int) -> Product2:
  """Return full detail for one product by ID."""
  return Product2(id=product_id, name="Clean Code", price_inr=499.0, in_stock=True)

@mcp.tool()
def calculate_sum(a: int, b: int) -> int:
  return a + b
# structuredContent → {"result": 8}

class SalesReport(BaseModel):
  month: str = Field(description="Month in YYYY-MM format")
  order_count: int
  total_inr: float

@mcp.tool()
def sales_report(month: str) -> SalesReport:
  """Return order count and revenue for one month (YYYY-MM)."""
  rows = [120.0, 380.0, 500.0]  # stand-in for a database query
  return SalesReport(month=month, order_count=len(rows), total_inr=sum(rows))
  # structuredContent -> {"month": "2026-08", "order_count": 3, "total_inr": 1000.0}

@mcp.tool(structured_output=False)
def sales_summary(month: str) -> str:
  """Return a one-line, human-readable sales summary for a month."""
  return f"3 orders totalling ₹1,000 in {month}."  # text only, no outputSchema


@mcp.tool(annotations=ToolAnnotations(read_only_hint=True, open_world_hint=False))
def list_tables() -> list[str]:
  return ["customers", "orders"]

@mcp.tool(annotations=ToolAnnotations(read_only_hint=False, destructive_hint=True,
                    idempotent_hint=False, open_world_hint=False))
def drop_customer(customer_id: int) -> str:
  return f"Customer {customer_id} deleted."

@mcp.tool(annotations=ToolAnnotations(read_only_hint=True, open_world_hint=True))
def fetch_url(url: str) -> str:
  return f"(contents of {url})"

@mcp.resource("greeting://{name}")
def get_greeting(name: str) -> str:
    """Get a personalized greeting"""
    return f"Hello, {name}!"
@mcp.prompt(title="Code Review")
def code_review(language: str, code: str) -> str:
  """Review code for style, unused imports, error handling and logic errors."""
  return (
    f"You are a senior {language} developer. Review the following code strictly for:\n"
    "1. Style compliance\n2. Unused imports\n3. Missing error handling\n4. Logic errors\n"
    f"Code:\n{code}\n"
    "Return findings as: [ISSUE TYPE] - [LINE NUMBER] - [DESCRIPTION]"
  )

import uuid
from mcp.server.mcpserver.exceptions import ToolError
BASKETS: dict[str, list[str]] = {}
@mcp.tool()
def create_basket() -> str:
  """Create an empty shopping basket. Returns a basket_id; baskets expire after 24 hours."""
  basket_id = f"bsk_{uuid.uuid4().hex[:8]}"
  BASKETS[basket_id] = []
  return basket_id

@mcp.tool()
def add_item(basket_id: str, sku: str) -> list[str]:
  """Add an item (by SKU) to a basket created with create_basket."""
  if basket_id not in BASKETS:
    raise ToolError(f"Unknown or expired basket {basket_id}. Call create_basket first.")
  BASKETS[basket_id].append(sku)
  return BASKETS[basket_id]

if __name__=="__main__":
    mcp.run(transport="stdio")
