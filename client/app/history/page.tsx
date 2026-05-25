"use client";

import { useEffect, useState } from "react";
import { useAuthStore } from "@/lib/store";
import { getMyHistory, getAllHistory, type HistoryEntry } from "@/lib/api";

export default function HistoryPage() {
  const { user } = useAuthStore();
  const [entries, setEntries] = useState<HistoryEntry[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const isAdmin = user?.role === "admin";

  useEffect(() => {
    (async () => {
      try {
        const data = isAdmin ? await getAllHistory() : await getMyHistory();
        setEntries(data);
      } catch (err) {
        setError(
          err instanceof Error ? err.message : "Failed to load history"
        );
      } finally {
        setLoading(false);
      }
    })();
  }, [isAdmin]);

  return (
    <div>
      <h1 className="text-2xl font-semibold text-[#e6edf3] mb-8 tracking-tight">
        {isAdmin ? "All History" : "My History"}
      </h1>

      {error && (
        <div className="bg-[#f8514926] border border-[#f8514966] text-[#f85149] px-4 py-2.5 rounded-lg text-sm mb-6">
          {error}
        </div>
      )}

      {loading ? (
        <div className="text-[#8b949e] text-center py-16 text-sm">Loading...</div>
      ) : entries.length === 0 ? (
        <div className="text-[#8b949e] text-center py-16 text-sm">
          No history entries yet.
        </div>
      ) : (
        <div className="bg-[#161b22] border border-[#30363d] rounded-xl overflow-hidden">
          <table className="w-full text-sm">
            <thead className="bg-[#0d1117] border-b border-[#30363d]">
              <tr>
                <th className="text-left px-5 py-3.5 font-medium text-[#8b949e] text-xs uppercase tracking-wider">
                  Event
                </th>
                <th className="text-left px-5 py-3.5 font-medium text-[#8b949e] text-xs uppercase tracking-wider">
                  Item
                </th>
                <th className="text-left px-5 py-3.5 font-medium text-[#8b949e] text-xs uppercase tracking-wider">
                  Qty
                </th>
                <th className="text-left px-5 py-3.5 font-medium text-[#8b949e] text-xs uppercase tracking-wider">
                  Status
                </th>
                <th className="text-left px-5 py-3.5 font-medium text-[#8b949e] text-xs uppercase tracking-wider">
                  Timestamp
                </th>
              </tr>
            </thead>
            <tbody className="divide-y divide-[#21262d]">
              {entries.map((entry) => (
                <tr key={entry.id} className="hover:bg-[#1c2128] transition-colors">
                  <td className="px-5 py-4 font-medium text-[#e6edf3]">
                    {entry.event_type.replace(".", " → ")}
                  </td>
                  <td className="px-5 py-4 text-[#e6edf3]">{entry.item_name}</td>
                  <td className="px-5 py-4 text-[#e6edf3]">{entry.quantity}</td>
                  <td className="px-5 py-4">
                    <span className="text-xs font-medium text-[#8b949e]">
                      {entry.status.toUpperCase()}
                    </span>
                  </td>
                  <td className="px-5 py-4 text-[#8b949e]">
                    {new Date(entry.event_timestamp).toLocaleString()}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
