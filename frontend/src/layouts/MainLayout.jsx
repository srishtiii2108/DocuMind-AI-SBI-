
import { useState } from "react";
import { NavLink, Outlet } from "react-router-dom";
import {
  LayoutDashboard,
  UploadCloud,
  Files,
  Table2,
  ShieldCheck,
  Download,
  Settings,
  Sparkles,
  Bell,
  Search,
  ChevronDown,
  Menu,
  X,
} from "lucide-react";

const navigation = [
  { name: "Dashboard", path: "/", icon: LayoutDashboard },
  { name: "Upload PDF", path: "/upload", icon: UploadCloud },
  { name: "Documents", path: "/documents", icon: Files },
  { name: "Results Explorer", path: "/results", icon: Table2 },
  { name: "Validation", path: "/validation", icon: ShieldCheck },
  { name: "Export Center", path: "/export", icon: Download },
];

export default function MainLayout() {
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);

  return (
    <div className="min-h-screen bg-[#0B0815] text-white">

      {/* Mobile Menu Button */}
      <button
        onClick={() => setMobileMenuOpen(!mobileMenuOpen)}
        className="fixed left-4 top-4 z-[60] rounded-lg bg-purple-600 p-3 text-white shadow-lg md:hidden"
        aria-label="Toggle navigation menu"
      >
        {mobileMenuOpen ? <X size={22} /> : <Menu size={22} />}
      </button>

      {/* Mobile Overlay */}
      {mobileMenuOpen && (
        <div
          onClick={() => setMobileMenuOpen(false)}
          className="fixed inset-0 z-30 bg-black/60 md:hidden"
        />
      )}

      {/* Sidebar */}
      <aside
        className={`fixed inset-y-0 left-0 z-40 flex w-64 flex-col border-r border-white/10 bg-[#100B1D] transition-transform duration-300 ${
          mobileMenuOpen
            ? "translate-x-0"
            : "-translate-x-full md:translate-x-0"
        }`}
      >

        {/* Brand */}
        <div className="flex h-20 items-center gap-3 border-b border-white/10 px-6">
          <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-gradient-to-br from-purple-500 to-pink-500 shadow-lg shadow-purple-500/20">
            <Sparkles size={22} />
          </div>

          <div>
            <h1 className="text-lg font-bold tracking-wide">
              DocuMind <span className="text-pink-400">AI</span>
            </h1>
            <p className="text-[10px] tracking-[2px] text-purple-300">
              DOCUMENT INTELLIGENCE
            </p>
          </div>
        </div>

        {/* Navigation */}
        <div className="flex-1 overflow-y-auto px-4 py-7">
          <p className="mb-4 px-3 text-xs font-semibold uppercase tracking-widest text-gray-500">
            Workspace
          </p>

          <nav className="space-y-2">
            {navigation.map((item) => {
              const Icon = item.icon;

              return (
                <NavLink
                  key={item.path}
                  to={item.path}
                  end={item.path === "/"}
                  onClick={() => setMobileMenuOpen(false)}
                  className={({ isActive }) =>
                    `flex items-center gap-3 rounded-xl px-4 py-3 text-sm transition-all duration-200 ${
                      isActive
                        ? "bg-gradient-to-r from-purple-600/30 to-pink-500/10 text-pink-300 ring-1 ring-purple-500/30"
                        : "text-gray-400 hover:bg-white/5 hover:text-white"
                    }`
                  }
                >
                  <Icon size={19} />
                  {item.name}
                </NavLink>
              );
            })}
          </nav>

          {/* AI Workspace */}
          <div className="mt-10 rounded-2xl border border-purple-500/20 bg-gradient-to-br from-purple-500/10 to-pink-500/5 p-4">
            <Sparkles size={20} className="mb-3 text-pink-400" />
            <h3 className="text-sm font-semibold">AI Workspace</h3>
            <p className="mt-2 text-xs leading-5 text-gray-400">
              Intelligent extraction and reconstruction for complex documents.
            </p>
          </div>
        </div>

        {/* Settings */}
        <div className="border-t border-white/10 p-4">
          <button className="flex w-full items-center gap-3 rounded-xl px-4 py-3 text-sm text-gray-400 transition hover:bg-white/5 hover:text-white">
            <Settings size={19} />
            Settings
          </button>
        </div>
      </aside>

      {/* Main Content */}
      <div className="min-h-screen md:ml-64">

        {/* Header */}
        <header className="sticky top-0 z-20 flex h-20 items-center justify-between border-b border-white/10 bg-[#0B0815]/90 px-4 pl-20 backdrop-blur-xl md:px-8">
          <div>
            <p className="text-sm text-gray-400">
              Intelligent Document Processing
            </p>
            <p className="text-xs text-purple-300">
              Your document intelligence workspace
            </p>
          </div>

          <div className="flex items-center gap-5">
            <button className="text-gray-400 transition hover:text-pink-400">
              <Search size={19} />
            </button>

            <button className="relative text-gray-400 transition hover:text-pink-400">
              <Bell size={19} />
              <span className="absolute -right-1 -top-1 h-2 w-2 rounded-full bg-pink-500" />
            </button>

            <div className="flex items-center gap-3 border-l border-white/10 pl-5">
              <div className="flex h-9 w-9 items-center justify-center rounded-full bg-gradient-to-br from-purple-500 to-pink-500 text-sm font-bold">
                S
              </div>

              <div className="hidden sm:block">
                <p className="text-sm font-medium">Workspace</p>
                <p className="text-xs text-gray-500">Administrator</p>
              </div>

              <ChevronDown size={16} className="text-gray-500" />
            </div>
          </div>
        </header>

        {/* Page Content */}
        <main className="p-4 md:p-8">
          <Outlet />
        </main>
      </div>
    </div>
  );
}

