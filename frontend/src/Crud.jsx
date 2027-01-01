import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api } from "./api";

export default function Crud({ title, path, parent, fields, filterField, heading, details }) {
    const empty = Object.fromEntries([[parent.key, ""], ...fields.map((f) => [f.name, f.options ? f.options[0] : ""])]);
    const noFilters = { search: "", [filterField]: "", date_from: "", date_to: "" };
    const [list, setList] = useState([]);
    const [parents, setParents] = useState([]);
    const [filters, setFilters] = useState(noFilters);
    const [form, setForm] = useState(empty);
    const [editId, setEditId] = useState(null);
    const [viewId, setViewId] = useState(null);
    const [loading, setLoading] = useState(true);
    const [saving, setSaving] = useState(false);
    const [error, setError] = useState("");
    const [success, setSuccess] = useState("");
    const filterOptions = fields.find((f) => f.name === filterField).options;

    async function load(f = filters) {
        setLoading(true);
        try {
            const query = new URLSearchParams(Object.entries(f).filter(([, v]) => v));
            setList(await api(`${path}?${query}`));
        } catch (err) {
            setError(err.message);
        } finally {
            setLoading(false);
        }
    }

    useEffect(() => {
        load();
        api(parent.path).then(setParents).catch((err) => setError(err.message));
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
        if (!form[parent.key] || fields.some((f) => !String(form[f.name]).trim())) {
            return setError("Saare fields bharen");
        }
        setSaving(true);
        try {
            const body = { ...form, [parent.key]: Number(form[parent.key]) };
            await api(editId ? `${path}/${editId}` : path, editId ? "PUT" : "POST", body);
            setSuccess(editId ? "Update ho gaya" : "Add ho gaya");
            reset();
            await load();
        } catch (err) {
            setError(err.message);
        } finally {
            setSaving(false);
        }
    }

    function edit(item) {
        setEditId(item.id);
        setForm(Object.fromEntries(Object.keys(empty).map((k) => [k, item[k]])));
        setError("");
        setSuccess("");
        window.scrollTo(0, 0);
    }

    async function remove(item) {
        if (!window.confirm("Delete karna hai?")) return;
        setError("");
        setSuccess("");
        try {
            const data = await api(`${path}/${item.id}`, "DELETE");
            setSuccess(data.message);
            if (editId === item.id) reset();
            await load();
        } catch (err) {
            setError(err.message);
        }
    }

    const toOptions = (options) => options.map((o) => <option key={o} value={o}>{o}</option>);

    return (
        <div className="card wide">
            <h2>{title}</h2>
            <Link to="/">Back</Link>

            <form onSubmit={save} noValidate>
                <h3>{editId ? "Edit" : "Add"}</h3>
                <select name={parent.key} value={form[parent.key]} onChange={change}>
                    <option value="">{parent.placeholder}</option>
                    {parents.map((p) => <option key={p.id} value={p.id}>{p[parent.label]}</option>)}
                </select>
                {fields.map((f) =>
                    f.options ? (
                        <select key={f.name} name={f.name} value={form[f.name]} onChange={change}>{toOptions(f.options)}</select>
                    ) : (
                        <textarea key={f.name} name={f.name} rows={f.rows} placeholder={f.placeholder} value={form[f.name]} onChange={change} />
                    )
                )}
                <button disabled={saving}>{saving ? "Saving..." : editId ? "Update" : "Add"}</button>
                {editId && <button type="button" onClick={reset}>Cancel</button>}
            </form>

            {error && <p className="error">{error}</p>}
            {success && <p className="success">{success}</p>}

            <form onSubmit={(e) => { e.preventDefault(); load(); }}>
                <h3>Search and Filter</h3>
                <input name="search" placeholder="Keyword" value={filters.search} onChange={filter} />
                <select name={filterField} value={filters[filterField]} onChange={filter}>
                    <option value="">All</option>
                    {toOptions(filterOptions)}
                </select>
                <label>From: <input type="date" name="date_from" value={filters.date_from} onChange={filter} /></label>
                <label>To: <input type="date" name="date_to" value={filters.date_to} onChange={filter} /></label>
                <button>Search</button>
                <button type="button" onClick={() => { setFilters(noFilters); load(noFilters); }}>Clear</button>
            </form>

            {loading && <p>Loading...</p>}
            {!loading && list.length === 0 && <p>Koi record nahi mila</p>}
            {list.map((item) => (
                <div key={item.id} className="item">
                    <b>{item[heading]}</b> <small>({item[filterField]}, {item.created_at.slice(0, 10)})</small>
                    {viewId === item.id && details.map((d) => <p key={d}>{item[d]}</p>)}
                    <div>
                        <button onClick={() => setViewId(viewId === item.id ? null : item.id)}>{viewId === item.id ? "Hide" : "View"}</button>{" "}
                        <button onClick={() => edit(item)}>Edit</button>{" "}
                        <button onClick={() => remove(item)}>Delete</button>
                    </div>
                </div>
            ))}
        </div>
    );
}