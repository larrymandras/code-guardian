slug = "test-product"
result = client.table("products").select("*").execute(query=f"slug=eq.{slug}")
params = {"query": f"name=eq.{name}"}
