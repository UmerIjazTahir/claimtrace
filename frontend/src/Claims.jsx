import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api } from "./api";

const empty = { article_id: "", text: "", claim_type: "fact", verdict: "" };
const noFilters = { search: "", verdict: "", claim_type: "", date_from: "", date_to: "" };
const verdicts = ["Supported", "Contradicted", "Insufficient evidence", "Needs verification"];

export default function Claims() {
    const [list, setList] = useState([]);
    const [articles, setArticles] = useState([]);
    const [filters, setFilters] = useState(noFilters);
    const [form, setForm] = useState(empty);
    const [editId, setEditId] = useState(null);
    const [viewId, setViewId] = useState(null);
    const [loading, setLoading] = useState(true);
    const [saving, setSaving] = useState(false);
    const [error, setError] = useState("");
    const [success, setSuccess] = useState("");

    async function load(f = filters) {
        setLoading(true);
        try {
            const query = new URLSearchParams(Object.entries(f).filter(([, v]) => v));
            setList(await api(`/claims?${query}`));
        } catch (err) {
            setError(err.message);
        } finally {
            setLoading(false);
        }
    }

    useEffect(() => {
        load();
        api("/articles").then(setArticles).catch((err) => setError(err.message));
    }, []);

    const change = (e) => setForm({ ...form, [e.target.name]: e.target.value });
    const filter = (e) => setFilters({ ...filters, [e.target.name]: e.target.value });

    function reset() {
        setForm(empty);
        setEditId(null);
    }

    async function save(e) {
        e.preventDefault();
        setError("");
        setSuccess("");
        if (!form.article_id) return setError("Article chunen");
        if (form.text.trim().length < 5) return setError("Claim kam az kam 5 characters ka ho");
        setSaving(true);
        try {
            const body = { ...form, article_id: Number(form.article_id) };
            await api(editId ? `/claims/${editId}` : "/claims", editId ? "PUT" : "POST", body);
            setSuccess(editId ? "Claim update ho gaya" : "Claim add ho gaya");
            reset();
            await load();
        } catch (err) {
            setError(err.message);
        } finally {
            setSaving(false);
        }
    }

    function edit(c) {
        setEditId(c.id);
        setForm({ article_id: c.article_id, text: c.text, claim_type: c.claim_type, verdict: c.verdict });
        setError("");
        setSuccess("");
        window.scrollTo(0, 0);
    }

    async function remove(c) {
        if (!window.confirm("Yeh claim delete karna hai?")) return;
        setError("");
        setSuccess("");
        try {
            const data = await api(`/claims/${c.id}`, "DELETE");
            setSuccess(data.message);
            if (editId === c.id) reset();
            await load();
        } catch (err) {
            setError(err.message);
        }
    }

    const verdictOptions = verdicts.map((v) => <option key={v} value={v}>{v}</option>);

    return (
        <div className="card wide">
            <h2>My Claims</h2>
            <Link to="/">Back</Link>

            <form onSubmit={save} noValidate>
                <h3>{editId ? "Edit Claim" : "Add Claim"}</h3>
                <select name="article_id" value={form.article_id} onChange={change}>
                    <option value="">Article chunen</option>
                    {articles.map((a) => <option key={a.id} value={a.id}>{a.title}</option>)}
                </select>
                <textarea name="text" rows="3" placeholder="Claim" value={form.text} onChange={change} />
                <select name="claim_type" value={form.claim_type} onChange={change}>
                    <option value="fact">Fact</option>
                    <option value="opinion">Opinion</option>
                </select>
                <select name="verdict" value={form.verdict} onChange={change}>
                    <option value="">No verdict yet</option>
                    {verdictOptions}
                </select>
                <button disabled={saving}>{saving ? "Saving..." : editId ? "Update" : "Add"}</button>
                {editId && <button type="button" onClick={reset}>Cancel</button>}
            </form>

            {error && <p className="error">{error}</p>}
            {success && <p className="success">{success}</p>}

            <form onSubmit={(e) => { e.preventDefault(); load(); }}>
                <h3>Search and Filter</h3>
                <input name="search" placeholder="Keyword" value={filters.search} onChange={filter} />
                <select name="verdict" value={filters.verdict} onChange={filter}>
                    <option value="">All verdicts</option>
                    {verdictOptions}
                </select>
                <select name="claim_type" value={filters.claim_type} onChange={filter}>
                    <option value="">All types</option>
                    <option value="fact">Fact</option>
                    <option value="opinion">Opinion</option>
                </select>
                <label>From: <input type="date" name="date_from" value={filters.date_from} onChange={filter} /></label>
                <label>To: <input type="date" name="date_to" value={filters.date_to} onChange={filter} /></label>
                <button>Search</button>
                <button type="button" onClick={() => { setFilters(noFilters); load(noFilters); }}>Clear</button>
            </form>

            {loading && <p>Loading...</p>}
            {!loading && list.length === 0 && <p>Koi claim nahi mila</p>}
            {list.map((c) => (
                <div key={c.id} className="item">
                    <b>{c.text}</b>
                    <br />
                    <small>{c.claim_type} | {c.verdict || "No verdict yet"}</small>
                    {viewId === c.id && <p>Article: {c.article_title}<br />Date: {c.created_at.slice(0, 10)}</p>}
                    <div>
                        <button onClick={() => setViewId(viewId === c.id ? null : c.id)}>{viewId === c.id ? "Hide" : "View"}</button>{" "}
                        <button onClick={() => edit(c)}>Edit</button>{" "}
                        <button onClick={() => remove(c)}>Delete</button>
                    </div>
                </div>
            ))}
        </div>
    );
}