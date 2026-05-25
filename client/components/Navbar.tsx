"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useAuthStore } from "@/lib/store";

export default function Navbar() {
  const { user, logout } = useAuthStore();
  const router = useRouter();

  const handleLogout = () => {
    logout();
    router.push("/login");
  };

  if (!user) return null;

  const isAdmin = user.role === "admin";

  return (
    <nav className="bg-[#161b22] border-b border-[#30363d] px-8 py-4 flex items-center justify-between">
      <div className="flex items-center gap-8">
        <Link href="/dashboard" className="text-lg font-semibold text-[#e6edf3] tracking-tight">
          📦 Office Supplies
        </Link>
        <div className="flex gap-5 text-sm">
          <Link
            href="/dashboard"
            className="text-[#8b949e] hover:text-[#e6edf3] transition-colors"
          >
            Dashboard
          </Link>
          {!isAdmin && (
            <Link
              href="/requests/new"
              className="text-[#8b949e] hover:text-[#e6edf3] transition-colors"
            >
              New Request
            </Link>
          )}
          <Link
            href="/history"
            className="text-[#8b949e] hover:text-[#e6edf3] transition-colors"
          >
            History
          </Link>
          {isAdmin && (
            <Link
              href="/inventory"
              className="text-[#8b949e] hover:text-[#e6edf3] transition-colors"
            >
              Inventory
            </Link>
          )}
        </div>
      </div>
      <div className="flex items-center gap-4 text-sm">
        <span className="text-[#8b949e]">
          {user.username}{" "}
          <span className="inline-block px-2 py-0.5 rounded text-xs font-medium bg-[#30363d] text-[#58a6ff]">
            {user.role}
          </span>
        </span>
        <button
          onClick={handleLogout}
          className="text-[#f85149] hover:text-[#ff7b72] transition-colors cursor-pointer"
        >
          Logout
        </button>
      </div>
    </nav>
  );
}
