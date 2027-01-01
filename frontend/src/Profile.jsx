import { useState } from "react";
import { Link } from "react-router-dom";
import { api } from "./api";

export default function Profile({ user, onUpdate }) {
    const [form, setForm] = useState({ name: user.name, email: user.email });
    const [error, setError] = useState("");
    const [success, setSuccess] = useState("");
    const [loading, setLoading] = useState(false);

    const change = (e) => setForm({ ...form, [e.target.name]: e.target.value });

    async function submit(e) {
        e.preventDefault();
        setError("");
        setSuccess("");
        if (!form.name.trim() || !form.email.trim()) return setError("Saare fields bharen");
        setLoading(true);
        try {
            onUpdate(await api("/profile", "PUT", form));
            setSuccess("Profile update ho gayi");
        } catch (err) {
            setError(err.message);
        } finally {
            setLoading(false);
        }
    }

    return (
        <form className="card" onSubmit={submit} noValidate>
            <h2>My Profile</h2>
            <p>Role: {user.role}</p>
            <input name="name" value={form.name} onChange={change} placeholder="Name" />
            <input name="email" value={form.email} onChange={change} placeholder="Email" />
            {error && <p className="error">{error}</p>}
            {success && <p className="success">{success}</p>}
            <button disabled={loading}>{loading ? "Saving..." : "Save"}</button>
            <Link to="/">Back</Link>
        </form>
    );
}