from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

mcp = MCPServer("orders")
ORDERS = {1: {"status": "pending"}, 2: {"status": "shipped"}}

@mcp.tool()
def cancel_order(order_id: int) -> str:
  """Cancel an order that has not shipped yet."""
  order = ORDERS.get(order_id)
  if order is None:
    # Reaches the model (isError: true), prefixed with "Error executing tool <name>:"
    raise ToolError(f"No order with id {order_id}. Use list_orders to find valid IDs.")
  if order["status"] == "shipped":
    raise ToolError("Order already shipped and cannot be cancelled. "
                    "Offer the customer a return instead.")
  order["status"] = "cancelled"
  return f"Order {order_id} cancelled."

if __name__=="__main__":
    mcp.run(transport="stdio")
