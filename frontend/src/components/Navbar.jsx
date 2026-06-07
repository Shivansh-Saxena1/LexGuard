import React from 'react';
import { Link, useLocation } from 'react-router-dom';
import { Shield, MessageSquare } from 'lucide-react';

export default function Navbar() {
  const location = useLocation();

  const navLinks = [
    { to: '/', label: 'Analyze' },
    { to: '/chat', label: 'Chat', icon: MessageSquare },
  ];

  return (
    <nav className="fixed top-0 left-0 right-0 z-50 bg-gray-900/80 backdrop-blur-md border-b border-gray-800">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between h-16">
          <div className="flex items-center gap-3">
            <Shield className="w-7 h-7 text-blue-400" />
            <span className="text-xl font-bold text-blue-400 tracking-tight">
              LexGuard
            </span>
            <span className="text-xs text-gray-500 ml-2 hidden sm:inline">AI-Powered Contract Risk Analysis</span>
          </div>

          <div className="flex items-center gap-6">
            {/* Nav Links */}
            <div className="flex items-center gap-1">
              {navLinks.map((link) => {
                const isActive = location.pathname === link.to;
                const Icon = link.icon;
                return (
                  <Link
                    key={link.to}
                    to={link.to}
                    className={`flex items-center gap-1.5 px-3 py-1.5 rounded-md text-sm font-medium transition-colors ${
                      isActive
                        ? 'text-blue-400 bg-blue-500/10'
                        : 'text-gray-400 hover:text-gray-200 hover:bg-gray-800'
                    }`}
                  >
                    {Icon && <Icon className="w-4 h-4" />}
                    {link.label}
                  </Link>
                );
              })}
            </div>

            <div className="text-right hidden sm:block">
              <p className="text-xs text-gray-400">Vishesh Saxena & Shivansh Saxena</p>
              <p className="text-[10px] text-gray-600">Rhett Legal Hackathon 2026</p>
            </div>
          </div>
        </div>
      </div>
    </nav>
  );
}
