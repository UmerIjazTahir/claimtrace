import { useState } from "react";
import { api } from "./api";

const noPassword = { current_password: "", new_password: "" };

export default function Profile({ user, onUpdate }) {
    const [form, setForm] = useState({ name: user.name, email: user.email });
    const [password, setPassword] = useState(noPassword);
    const [error, setError] = useState("");
    const [success, setSuccess] = useState("");
    const [loading, setLoading] = useState(false);

    const change = (e) => setForm({ ...form, [e.target.name]: e.target.value });
    const changePassword = (e) => setPassword({ ...password, [e.target.name]: e.target.value });

    async function run(action) {
        setError("");
        setSuccess("");
        setLoading(true);
        try {
            await action();
        } catch (err) {
            setError(err.message);
        } finally {
            setLoading(false);
        }
    }

    function saveProfile(e) {
        e.preventDefault();
        if (!form.name.trim() || !form.email.trim()) return setError("Saare fields bharen");
        run(async () => {
            onUpdate(await api("/profile", "PUT", form));
            setSuccess("Profile update ho gayi");
        });
    }

    function savePassword(e) {
        e.preventDefault();
        if (!password.current_password || password.new_password.length < 8) {
            return setError("Purana password aur kam az kam 8 characters ka naya password likhen");
        }
        run(async () => {
            const data = await api("/profile/password", "PUT", password);
            setPassword(noPassword);
            setSuccess(data.message);
        });
    }

    return (
        <div className="card">
            <h2>My Profile</h2>
            <p>Role: {user.role}</p>
            {error && <p className="error">{error}</p>}
            {success && <p className="success">{success}</p>}

            <form onSubmit={saveProfile} noValidate>
                <input name="name" value={form.name} onChange={change} placeholder="Name" />
                <input name="email" value={form.email} onChange={change} placeholder="Email" />
                <button disabled={loading}>Save profile</button>
            </form>

            <h3>Settings: Change password</h3>
            <form onSubmit={savePassword} noValidate>
                <input type="password" name="current_password" value={password.current_password} onChange={changePassword} placeholder="Purana password" />
                <input type="password" name="new_password" value={password.new_password} onChange={changePassword} placeholder="Naya password" />
                <button disabled={loading}>Change password</button>
            </form>
        </div>
    );
}