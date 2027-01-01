import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api } from "./api";

export default function Admin({ user }) {
    const [users, setUsers] = useState([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState("");
    const [success, setSuccess] = useState("");

    useEffect(() => {
        api("/admin/users")
            .then(setUsers)
            .catch((err) => setError(err.message))
            .finally(() => setLoading(false));
    }, []);

    async function remove(target) {
        if (!window.confirm(`${target.name} ko delete karna hai?`)) return;
        setError("");
        setSuccess("");
        try {
            const data = await api(`/admin/users/${target.id}`, "DELETE");
            setUsers(users.filter((u) => u.id !== target.id));
            setSuccess(data.message);
        } catch (err) {
            setError(err.message);
        }
    }

    return (
        <div className="card">
            <h2>All Users</h2>
            {loading && <p>Loading...</p>}
            {error && <p className="error">{error}</p>}
            {success && <p className="success">{success}</p>}
            {!loading && !error && users.length === 0 && <p>Koi user nahi</p>}
            {users.map((u) => (
                <div key={u.id}>
                    <b>{u.name}</b> ({u.role}) <br />
                    {u.email}{" "}
                    {u.id !== user.id && <button onClick={() => remove(u)}>Delete</button>}
                </div>
            ))}
            <Link to="/">Back</Link>
        </div>
    );
}