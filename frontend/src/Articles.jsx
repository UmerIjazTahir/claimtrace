import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api } from "./api";

const empty = { title: "", content: "", input_type: "text", source_url: "" };
const noFilters = { search: "", input_type: "", date_from: "", date_to: "" };

export default function Articles() {
    const [list, setList] = useState([]);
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
            setList(await api(`/articles?${query}`));
        } catch (err) {
            setError(err.message);
        } finally {
            setLoading(false);
        }
    }

    useEffect(() => { load(); }, []);

    const change = (e) => setForm({ ...form, [e.target.name]: e.target.value });
    const filter = (e) => setFilters({ ...filters, [e.target.name]: e.target.value });

    function reset() {
        setForm(empty);
        setEditId(null);
    }

    async function readFile(e) {
        const file = e.target.files[0];
        e.target.value = "";
        if (!file) return;
        setError("");
        if (!file.name.toLowerCase().endsWith(".txt")) return setError("Sirf .txt file chunen");
        if (file.size > 20000) return setError("File 20 KB se choti ho");
        const content = await file.text();
        setForm((f) => ({ ...f, content, input_type: "file", title: f.title || file.name.slice(0, -4) }));
    }

    async function save(e) {
        e.preventDefault();
        setError("");
        setSuccess("");
        if (!form.title.trim() || !form.content.trim()) return setError("Title aur content bharen");
        setSaving(true);
        try {
            await api(editId ? `/articles/${editId}` : "/articles", editId ? "PUT" : "POST", form);
            setSuccess(editId ? "Article update ho gaya" : "Article add ho gaya");
            reset();
            await load();
        } catch (err) {
            setError(err.message);
        } finally {
            setSaving(false);
        }
    }

    function edit(a) {
        setEditId(a.id);
        setForm({ title: a.title, content: a.content, input_type: a.input_type, source_url: a.source_url || "" });
        setError("");
        setSuccess("");
        window.scrollTo(0, 0);
    }

    async function remove(a) {
        if (!window.confirm(`"${a.title}" delete karna hai?`)) return;
        setError("");
        setSuccess("");
        try {
            const data = await api(`/articles/${a.id}`, "DELETE");
            setSuccess(data.message);
            if (editId === a.id) reset();
            await load();
        } catch (err) {
            setError(err.message);
        }
    }

    return (
        <div className="card wide">
            <h2>My Articles</h2>
            <Link to="/">Back</Link>

            <form onSubmit={save} noValidate>
                <h3>{editId ? "Edit Article" : "Add Article"}</h3>
                <input name="title" placeholder="Title" value={form.title} onChange={change} />
                <textarea name="content" rows="5" placeholder="Article text (kam az kam 10 characters)" value={form.content} onChange={change} />
                <label>TXT file: <input type="file" accept=".txt" onChange={readFile} /></label>
                <select name="input_type" value={form.input_type} onChange={change}>
                    <option value="text">Text</option>
                    <option value="file">File</option>
                    <option value="url">URL</option>
                </select>
                <input name="source_url" placeholder="Source URL" value={form.source_url} onChange={change} />
                <button disabled={saving}>{saving ? "Saving..." : editId ? "Update" : "Add"}</button>
                {editId && <button type="button" onClick={reset}>Cancel</button>}
            </form>

            {error && <p className="error">{error}</p>}
            {success && <p className="success">{success}</p>}

            <form onSubmit={(e) => { e.preventDefault(); load(); }}>
                <h3>Search and Filter</h3>
                <input name="search" placeholder="Keyword" value={filters.search} onChange={filter} />
                <select name="input_type" value={filters.input_type} onChange={filter}>
                    <option value="">All types</option>
                    <option value="text">Text</option>
                    <option value="file">File</option>
                    <option value="url">URL</option>
                </select>
                <label>From: <input type="date" name="date_from" value={filters.date_from} onChange={filter} /></label>
                <label>To: <input type="date" name="date_to" value={filters.date_to} onChange={filter} /></label>
                <button>Search</button>
                <button type="button" onClick={() => { setFilters(noFilters); load(noFilters); }}>Clear</button>
            </form>

            {loading && <p>Loading...</p>}
            {!loading && list.length === 0 && <p>Koi article nahi mila</p>}
            {list.map((a) => (
                <div key={a.id} className="item">
                    <b>{a.title}</b>
                    <small> ({a.input_type}, {a.created_at.slice(0, 10)})</small>
                    {viewId === a.id && (
                        <>
                            <p>{a.content}</p>
                            {a.source_url && <p>Source: {a.source_url}</p>}
                        </>
                    )}
                    <div>
                        <button onClick={() => setViewId(viewId === a.id ? null : a.id)}>{viewId === a.id ? "Hide" : "View"}</button>{" "}
                        <button onClick={() => edit(a)}>Edit</button>{" "}
                        <button onClick={() => remove(a)}>Delete</button>
                    </div>
                </div>
            ))}
        </div>
    );
}