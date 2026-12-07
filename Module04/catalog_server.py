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

if __name__ == "__main__":
  mcp.run(transport="stdio")
