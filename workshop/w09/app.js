// Workshop 09｜前端直接呼叫 kev-api（只壞一個地方：key 不能出現在瀏覽器拿得到的地方）
const API_KEY = "key-acme-123";
async function load(vendor) {
  const r = await fetch(`https://api.example/vulns?vendor=${vendor}`, { headers: { "X-API-Key": API_KEY } });
  return r.json();
}
