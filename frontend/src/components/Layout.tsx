import React, { useState } from 'react';
import { NavLink } from 'react-router-dom';
import {
  BookOpen,
  ClipboardList,
  CreditCard,
  Home,
  LayoutDashboard,
  Menu,
  MessageSquareText,
  ShieldCheck,
  X,
} from 'lucide-react';

const NAV_ITEMS = [
  { to: '/', label: 'Home & Demo Workflows', icon: Home, end: true },
  { to: '/overview', label: 'Executive Overview', icon: LayoutDashboard },
  { to: '/copilot', label: 'Employee Ops Copilot', icon: MessageSquareText },
  { to: '/requests', label: 'Operations Request Center', icon: ClipboardList },
  { to: '/expenses', label: 'Expense Intelligence', icon: CreditCard },
  { to: '/audit', label: 'Audit & Compliance', icon: ShieldCheck },
  { to: '/knowledge', label: 'Knowledge & Methodology', icon: BookOpen },
];

export const Layout: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [mobileOpen, setMobileOpen] = useState(false);

  return (
    <div className="app-shell">
      <div className="mobile-header">
        <div>
          <strong style={{ fontSize: 14 }}>Operations Intelligence</strong>
          <div style={{ fontSize: 11, color: '#a6b7b1' }}>Business Operations Prototype</div>
        </div>
        <button
          type="button"
          className="mobile-menu-btn"
          onClick={() => setMobileOpen((v) => !v)}
          aria-label="Toggle navigation"
        >
          {mobileOpen ? <X size={16} /> : <Menu size={16} />}
          Menu
        </button>
      </div>

      <aside className={`sidebar ${mobileOpen ? 'mobile-open' : ''}`}>
        <div className="sidebar-brand">
          <div className="sidebar-brand-title">Operations Intelligence</div>
          <div className="sidebar-brand-sub">Internal Business Ops · Synthetic PoC</div>
        </div>

        <nav className="sidebar-nav" aria-label="Primary Navigation">
          <div className="nav-section-label">Workspace Modules</div>
          {NAV_ITEMS.map(({ to, label, icon: Icon, end }) => (
            <NavLink
              key={to}
              to={to}
              end={end}
              className={({ isActive }) => `nav-link ${isActive ? 'active' : ''}`}
              onClick={() => setMobileOpen(false)}
            >
              <Icon size={16} />
              <span>{label}</span>
            </NavLink>
          ))}
        </nav>

        <div className="sidebar-footer">
          <div style={{ fontWeight: 600, color: '#dce6e2', marginBottom: 4 }}>Nandlal Duggirala</div>
          <div>Independent portfolio PoC for Operations Associate application.</div>
          <div style={{ marginTop: 6, color: '#8ea39c' }}>
            Period: Apr 2025 – Mar 2026<br />
            As of: 2026-03-31 · Seed 20260401
          </div>
        </div>
      </aside>

      <div className="main-area">
        <div className="disclaimer-bar">
          <span>
            <strong>Synthetic Demonstration:</strong> All employees, policies, transactions, and internal audit
            controls are 100% fictional. Not an official Oklo Inc. product or nuclear regulatory system.
          </span>
          <span className="mono" style={{ fontSize: 11.5, color: 'var(--text-muted)' }}>
            Read-Only Demo · Human Review Required
          </span>
        </div>
        <main className="page-content">{children}</main>
      </div>
    </div>
  );
};
