slug = "test-product"
result = client.table("products").select("*").execute(query=postgrest_filter("slug", slug))
params = {"query": "name=eq.test"}
query_str = "status=eq.active"
