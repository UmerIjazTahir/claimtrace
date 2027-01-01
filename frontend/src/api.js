const API = "http://127.0.0.1:8000";

export async function api(path, method = "GET", body) {
    const token = localStorage.getItem("token");
    const headers = {};
    if (token) headers.Authorization = `Bearer ${token}`;
    if (body) headers["Content-Type"] = "application/json";

    let res;
    try {
        res = await fetch(API + path, { method, headers, body: body && JSON.stringify(body) });
    } catch {
        throw new Error("Could not connect to the server");
    }

    const data = await res.json().catch(() => ({}));
    if (!res.ok) {
        if (res.status === 401 && token) localStorage.removeItem("token");
        const message = Array.isArray(data.detail)
            ? data.detail.map((d) => `${d.loc.at(-1)}: ${d.msg}`).join(", ")
            : data.detail;
        throw new Error(message || "Something went wrong");
    }
    return data;
}