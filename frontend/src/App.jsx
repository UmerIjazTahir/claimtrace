import { useEffect, useState } from "react";
import { BrowserRouter, Routes, Route, Navigate, Link, NavLink } from "react-router-dom";
import { api } from "./api";
import Dashboard from "./Dashboard";
import Profile from "./Profile";
import Admin from "./Admin";
import Articles from "./Articles";
import Claims from "./Claims";
import Reports from "./Reports";
import Evidence from "./Evidence";

function AuthForm({ isRegister, onLogin }) {
  const [form, setForm] = useState({ name: "", email: "", password: "" });
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const change = (e) => setForm({ ...form, [e.target.name]: e.target.value });

  async function submit(e) {
    e.preventDefault();
    setError("");
    if (!form.email.trim() || !form.password || (isRegister && !form.name.trim())) {
      return setError("Please fill in all fields");
    }
    if (isRegister && form.password.length < 8) {
      return setError("Password must be at least 8 characters");
    }
    setLoading(true);
    try {
      const body = isRegister ? form : { email: form.email, password: form.password };
      const data = await api(isRegister ? "/auth/register" : "/auth/login", "POST", body);
      localStorage.setItem("token", data.token);
      onLogin(data.user);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <form className="card" onSubmit={submit} noValidate>
      <h1>ClaimTrace</h1>
      <h2>{isRegister ? "Register" : "Login"}</h2>
      {isRegister && <input name="name" placeholder="Name" value={form.name} onChange={change} />}
      <input name="email" type="email" placeholder="Email" value={form.email} onChange={change} />
      <input name="password" type="password" placeholder="Password" value={form.password} onChange={change} />
      {error && <p className="error">{error}</p>}
      <button disabled={loading}>{loading ? "Please wait..." : isRegister ? "Register" : "Login"}</button>
      <Link to={isRegister ? "/login" : "/register"}>
        {isRegister ? "Have an account? Login" : "Create a new account"}
      </Link>
    </form>
  );
}

export default function App() {
  const [user, setUser] = useState(null);
  const [checking, setChecking] = useState(() => !!localStorage.getItem("token"));

  useEffect(() => {
    if (!localStorage.getItem("token")) return;
    api("/auth/me")
      .then(setUser)
      .catch(() => { })
      .finally(() => setChecking(false));
  }, []);

  function logout() {
    localStorage.removeItem("token");
    setUser(null);
  }

  if (checking) return <p>Loading...</p>;

  const guard = (page) => (user ? page : <Navigate to="/login" />);

  return (
    <BrowserRouter>
      {user && (
        <nav>
          <b>ClaimTrace</b>
          <NavLink to="/" end>Dashboard</NavLink>
          <NavLink to="/articles">Articles</NavLink>
          <NavLink to="/claims">Claims</NavLink>
          <NavLink to="/evidence">Evidence</NavLink>
          <NavLink to="/reports">Reports</NavLink>
          <NavLink to="/profile">Profile</NavLink>
          {user.role === "admin" && <NavLink to="/admin">Users</NavLink>}
          <button onClick={logout}>Logout</button>
        </nav>
      )}
      <main>
        <Routes>
          <Route path="/login" element={user ? <Navigate to="/" /> : <AuthForm key="login" onLogin={setUser} />} />
          <Route path="/register" element={user ? <Navigate to="/" /> : <AuthForm key="register" isRegister onLogin={setUser} />} />
          <Route path="/" element={guard(<Dashboard user={user} />)} />
          <Route path="/profile" element={guard(<Profile user={user} onUpdate={setUser} />)} />
          <Route path="/articles" element={guard(<Articles />)} />
          <Route path="/claims" element={guard(<Claims />)} />
          <Route path="/evidence" element={guard(<Evidence />)} />
          <Route path="/reports" element={guard(<Reports />)} />
          <Route path="/admin" element={user?.role === "admin" ? <Admin user={user} /> : <Navigate to="/" />} />
          <Route path="*" element={<Navigate to="/" />} />
        </Routes>
      </main>
    </BrowserRouter>
  );
}