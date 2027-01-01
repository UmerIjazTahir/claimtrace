import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api } from "./api";

export default function Dashboard({ user }) {
    const [data, setData] = useState(null);
    const [error, setError] = useState("");

    useEffect(() => {
        api("/dashboard").then(setData).catch((err) => setError(err.message));
    }, []);

    if (error) return <p className="error">{error}</p>;
    if (!data) return <p>Loading...</p>;

    const claims = data.totals.Claims;

    return (
        <div className="dash">
            <h1>Welcome, {user.name}</h1>
            <p className="muted">{user.role === "admin" ? "All users ka data" : "Aap ka data"}</p>

            <div className="stats">
                {Object.entries(data.totals).map(([name, count]) => (
                    <Link key={name} to={`/${name.toLowerCase()}`} className="stat">
                        <strong>{count}</strong>
                        <span>{name}</span>
                    </Link>
                ))}
            </div>

            <div className="columns">
                <section>
                    <h3>Verdicts</h3>
                    {data.verdicts.map((v, i) => (
                        <div key={v.name} className="bar-row">
                            <div><span>{v.name}</span><b>{v.count}</b></div>
                            <div className="track">
                                <div className={`fill v${i}`} style={{ width: `${claims ? (v.count / claims) * 100 : 0}%` }} />
                            </div>
                        </div>
                    ))}
                    <p className="muted">Reports: {data.final} final, {data.draft} draft</p>
                </section>

                <section>
                    <h3>Recent activity</h3>
                    {data.activity.length === 0 && <p>Abhi koi activity nahi</p>}
                    {data.activity.map((a, i) => (
                        <div key={i} className="activity">
                            <small>{a.kind} · {a.date.slice(0, 10)}</small>
                            <p>{a.text.length > 80 ? a.text.slice(0, 80) + "..." : a.text}</p>
                        </div>
                    ))}
                </section>
            </div>
        </div>
    );
}