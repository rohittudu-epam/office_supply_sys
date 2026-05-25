"use client";

import { useEffect, useState } from "react";
import { useAuthStore } from "@/lib/store";
import {
  getMyRequests,
  getAllRequests,
  reviewRequest,
  type SupplyRequest,
} from "@/lib/api";

function StatusBadge({ status }: { status: string }) {
  const colors: Record<string, string> = {
    pending: "bg-[#d2992226] text-[#d29922] border border-[#d2992266]",
    approved: "bg-[#3fb95026] text-[#3fb950] border border-[#3fb95066]",
    rejected: "bg-[#f8514926] text-[#f85149] border border-[#f8514966]",
  };
  return (
    <span
      className={`px-2.5 py-0.5 rounded-full text-xs font-medium ${colors[status] || "bg-[#30363d] text-[#8b949e]"}`}
    >
      {status.toUpperCase()}
    </span>
  );
}

export default function DashboardPage() {
  const { user } = useAuthStore();
  const [requests, setRequests] = useState<SupplyRequest[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [actionLoading, setActionLoading] = useState<string | null>(null);
  const [rejectId, setRejectId] = useState<string | null>(null);
  const [rejectReason, setRejectReason] = useState("");

  const isAdmin = user?.role === "admin";

  const loadRequests = async () => {
    setLoading(true);
    setError("");
    try {
      const data = isAdmin ? await getAllRequests() : await getMyRequests();
      setRequests(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load requests");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadRequests();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const handleApprove = async (id: string) => {
    setActionLoading(id);
    try {
      const updated = await reviewRequest(id, "approve");
      setRequests((prev) =>
        prev.map((r) => (r.id === id ? updated : r))
      );
    } catch (err) {
      alert(err instanceof Error ? err.message : "Failed to approve");
    } finally {
      setActionLoading(null);
    }
  };

  const handleReject = async () => {
    if (!rejectId) return;
    setActionLoading(rejectId);
    try {
      const updated = await reviewRequest(
        rejectId,
        "reject",
        rejectReason || undefined
      );
      setRequests((prev) =>
        prev.map((r) => (r.id === rejectId ? updated : r))
      );
      setRejectId(null);
      setRejectReason("");
    } catch (err) {
      alert(err instanceof Error ? err.message : "Failed to reject");
    } finally {
      setActionLoading(null);
    }
  };

  return (
    <div>
      <div className="flex items-center justify-between mb-8">
        <h1 className="text-2xl font-semibold text-[#e6edf3] tracking-tight">
          {isAdmin ? "All Requests" : "My Requests"}
        </h1>
        <button
          onClick={loadRequests}
          className="text-sm text-[#58a6ff] hover:text-[#79c0ff] transition-colors cursor-pointer"
        >
          Refresh
        </button>
      </div>

      {error && (
        <div className="bg-[#f8514926] border border-[#f8514966] text-[#f85149] px-4 py-2.5 rounded-lg text-sm mb-6">
          {error}
        </div>
      )}

      {loading ? (
        <div className="text-[#8b949e] text-center py-16 text-sm">Loading...</div>
      ) : requests.length === 0 ? (
        <div className="text-[#8b949e] text-center py-16 text-sm">
          No requests found.
        </div>
      ) : (
        <div className="bg-[#161b22] border border-[#30363d] rounded-xl overflow-hidden">
          <table className="w-full text-sm">
            <thead className="bg-[#0d1117] border-b border-[#30363d]">
              <tr>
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
                  Remarks
                </th>
                <th className="text-left px-5 py-3.5 font-medium text-[#8b949e] text-xs uppercase tracking-wider">
                  Date
                </th>
                {isAdmin && (
                  <th className="text-left px-5 py-3.5 font-medium text-[#8b949e] text-xs uppercase tracking-wider">
                    Actions
                  </th>
                )}
              </tr>
            </thead>
            <tbody className="divide-y divide-[#21262d]">
              {requests.map((req) => (
                <tr key={req.id} className="hover:bg-[#1c2128] transition-colors">
                  <td className="px-5 py-4 font-medium text-[#e6edf3]">{req.item_name}</td>
                  <td className="px-5 py-4 text-[#e6edf3]">{req.quantity}</td>
                  <td className="px-5 py-4">
                    <StatusBadge status={req.status} />
                  </td>
                  <td className="px-5 py-4 text-[#8b949e]">
                    {req.remarks || "—"}
                  </td>
                  <td className="px-5 py-4 text-[#8b949e]">
                    {new Date(req.created_at).toLocaleDateString()}
                  </td>
                  {isAdmin && (
                    <td className="px-5 py-4">
                      {req.status === "pending" && (
                        <div className="flex gap-2">
                          <button
                            onClick={() => handleApprove(req.id)}
                            disabled={actionLoading === req.id}
                            className="px-3 py-1.5 bg-[#238636] text-white rounded-md text-xs font-medium hover:bg-[#2ea043] disabled:opacity-50 transition-colors cursor-pointer"
                          >
                            Approve
                          </button>
                          <button
                            onClick={() => setRejectId(req.id)}
                            disabled={actionLoading === req.id}
                            className="px-3 py-1.5 bg-[#da3633] text-white rounded-md text-xs font-medium hover:bg-[#f85149] disabled:opacity-50 transition-colors cursor-pointer"
                          >
                            Reject
                          </button>
                        </div>
                      )}
                      {req.status === "rejected" && req.rejection_reason && (
                        <span className="text-xs text-[#f85149]">
                          {req.rejection_reason}
                        </span>
                      )}
                    </td>
                  )}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {/* Reject modal */}
      {rejectId && (
        <div className="fixed inset-0 bg-black/60 backdrop-blur-sm flex items-center justify-center z-50">
          <div className="bg-[#161b22] border border-[#30363d] rounded-xl shadow-2xl p-6 w-full max-w-sm">
            <h2 className="text-lg font-semibold text-[#e6edf3] mb-4">Reject Request</h2>
            <textarea
              placeholder="Reason for rejection (optional)"
              value={rejectReason}
              onChange={(e) => setRejectReason(e.target.value)}
              className="w-full bg-[#0d1117] border border-[#30363d] rounded-lg px-3.5 py-2.5 text-sm text-[#e6edf3] placeholder-[#484f58] mb-5 focus:outline-none focus:ring-2 focus:ring-[#58a6ff] focus:border-transparent transition-all"
              rows={3}
            />
            <div className="flex justify-end gap-3">
              <button
                onClick={() => {
                  setRejectId(null);
                  setRejectReason("");
                }}
                className="px-4 py-2 text-sm text-[#8b949e] hover:text-[#e6edf3] transition-colors cursor-pointer"
              >
                Cancel
              </button>
              <button
                onClick={handleReject}
                disabled={actionLoading === rejectId}
                className="px-4 py-2 bg-[#da3633] text-white text-sm rounded-lg font-medium hover:bg-[#f85149] disabled:opacity-50 transition-colors cursor-pointer"
              >
                Confirm Reject
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
