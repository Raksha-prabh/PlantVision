export async function readApiError(res) {
  const text = await res.text().catch(() => "");
  let body;
  try {
    body = text ? JSON.parse(text) : {};
  } catch {
    body = { detail: text };
  }

  const detail = body?.detail;
  if (typeof detail === "string") return detail;

  if (Array.isArray(detail)) {
    return detail.map((item) => {
      if (typeof item === "string") return item;
      if (item && typeof item === "object") {
        const field = Array.isArray(item.loc)
          ? item.loc.filter((part) => part !== "body").join(".")
          : "";
        return `${field ? `${field}: ` : ""}${item.msg || JSON.stringify(item)}`;
      }
      return String(item);
    }).join("; ") || `Request failed (${res.status}).`;
  }

  if (detail && typeof detail === "object") {
    return detail.msg || JSON.stringify(detail);
  }

  return body?.message || text || `Request failed (${res.status}).`;
}
