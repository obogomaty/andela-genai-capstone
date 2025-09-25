import React, { useState } from "react";
import { NavLink } from "react-router-dom";

export default function Header() {
  const [open, setOpen] = useState(false);

  return (
    <header className='app-header'>
      <div className='container'>
        <h1 className='brand'>Study Notes AI</h1>

        <button
          className={`hamburger ${open ? "open" : ""}`}
          aria-label='Toggle navigation'
          aria-expanded={open}
          onClick={() => setOpen((s) => !s)}
        >
          <span />
          <span />
          <span />
        </button>

        <nav className={`nav ${open ? "open" : ""}`} onClick={() => setOpen(false)}>
          <NavLink to='/' end className={({ isActive }) => (isActive ? "nav-link active" : "nav-link")}>
            Home
          </NavLink>
          <NavLink to='/docs' className={({ isActive }) => (isActive ? "nav-link active" : "nav-link")}>
            Docs
          </NavLink>
        </nav>
      </div>
    </header>
  );
}
