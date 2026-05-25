"use client";

import { useEffect, useState } from "react";
import { useAuthStore } from "@/lib/store";
import {
  getInventory,
  addInventoryItem,
  updateInventoryItem,
  type InventoryItem,
} from "@/lib/api";
import { useRouter } from "next/navigation";

export default function InventoryPage() {
  const { user } = useAuthStore();
  const router = useRouter();
  const [items, setItems] = useState<InventoryItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [showAdd, setShowAdd] = useState(false);
  const [newName, setNewName] = useState("");
  const [newQty, setNewQty] = useState(0);
  const [editItem, setEditItem] = useState<string | null>(null);
  const [editQty, setEditQty] = useState(0);
  const [actionLoading, setActionLoading] = useState(false);

  useEffect(() => {
    if (user?.role !== "admin") {
      router.push("/dashboard");
      return;
    }
    loadInventory();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [user]);

  const loadInventory = async () => {
    setLoading(true);
    try {
      const data = await getInventory();
      setItems(data);
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Failed to load inventory"
      );
    } finally {
      setLoading(false);
    }
  };

  const handleAdd = async (e: React.FormEvent) => {
    e.preventDefault();
    setActionLoading(true);
    try {
      const item = await addInventoryItem({
        item_name: newName,
        quantity: newQty,
      });
      setItems((prev) => [...prev, item]);
      setShowAdd(false);
      setNewName("");
      setNewQty(0);
    } catch (err) {
      alert(err instanceof Error ? err.message : "Failed to add item");
    } finally {
      setActionLoading(false);
    }
  };

  const handleUpdate = async (itemName: string) => {
    setActionLoading(true);
    try {
      const updated = await updateInventoryItem(itemName, editQty);
      setItems((prev) =>
        prev.map((i) => (i.item_name === itemName ? updated : i))
      );
      setEditItem(null);
    } catch (err) {
      alert(err instanceof Error ? err.message : "Failed to update");
    } finally {
      setActionLoading(false);
    }
  };

  return (
    <div>
      <div className="flex items-center justify-between mb-8">
        <h1 className="text-2xl font-semibold text-[#e6edf3] tracking-tight">Inventory</h1>
        <div className="flex gap-3">
          <button
            onClick={loadInventory}
            className="text-sm text-[#58a6ff] hover:text-[#79c0ff] transition-colors cursor-pointer"
          >
            Refresh
          </button>
          <button
            onClick={() => setShowAdd(true)}
            className="px-4 py-2.5 bg-[#238636] text-white rounded-lg text-sm font-medium hover:bg-[#2ea043] transition-colors cursor-pointer"
          >
            + Add Item
          </button>
        </div>
      </div>

      {error && (
        <div className="bg-[#f8514926] border border-[#f8514966] text-[#f85149] px-4 py-2.5 rounded-lg text-sm mb-6">
          {error}
        </div>
      )}

      {showAdd && (
        <form
          onSubmit={handleAdd}
          className="bg-[#161b22] border border-[#30363d] rounded-xl p-5 mb-6 flex gap-4 items-end"
        >
          <div className="flex-1">
            <label className="block text-sm font-medium text-[#e6edf3] mb-1.5">
              Item Name
            </label>
            <input
              value={newName}
              onChange={(e) => setNewName(e.target.value)}
              required
              className="w-full bg-[#0d1117] border border-[#30363d] rounded-lg px-3.5 py-2.5 text-sm text-[#e6edf3] placeholder-[#484f58] focus:outline-none focus:ring-2 focus:ring-[#58a6ff] focus:border-transparent transition-all"
            />
          </div>
          <div className="w-32">
            <label className="block text-sm font-medium text-[#e6edf3] mb-1.5">
              Quantity
            </label>
            <input
              type="number"
              value={newQty}
              onChange={(e) => setNewQty(parseInt(e.target.value) || 0)}
              min={0}
              className="w-full bg-[#0d1117] border border-[#30363d] rounded-lg px-3.5 py-2.5 text-sm text-[#e6edf3] focus:outline-none focus:ring-2 focus:ring-[#58a6ff] focus:border-transparent transition-all"
            />
          </div>
          <button
            type="submit"
            disabled={actionLoading}
            className="px-4 py-2.5 bg-[#238636] text-white rounded-lg text-sm font-medium hover:bg-[#2ea043] disabled:opacity-50 transition-colors cursor-pointer"
          >
            Add
          </button>
          <button
            type="button"
            onClick={() => setShowAdd(false)}
            className="px-4 py-2.5 text-sm text-[#8b949e] hover:text-[#e6edf3] transition-colors cursor-pointer"
          >
            Cancel
          </button>
        </form>
      )}

      {loading ? (
        <div className="text-[#8b949e] text-center py-16 text-sm">Loading...</div>
      ) : items.length === 0 ? (
        <div className="text-[#8b949e] text-center py-16 text-sm">
          No inventory items. Add one to get started.
        </div>
      ) : (
        <div className="bg-[#161b22] border border-[#30363d] rounded-xl overflow-hidden">
          <table className="w-full text-sm">
            <thead className="bg-[#0d1117] border-b border-[#30363d]">
              <tr>
                <th className="text-left px-5 py-3.5 font-medium text-[#8b949e] text-xs uppercase tracking-wider">
                  Item Name
                </th>
                <th className="text-left px-5 py-3.5 font-medium text-[#8b949e] text-xs uppercase tracking-wider">
                  Stock
                </th>
                <th className="text-left px-5 py-3.5 font-medium text-[#8b949e] text-xs uppercase tracking-wider">
                  Last Updated
                </th>
                <th className="text-left px-5 py-3.5 font-medium text-[#8b949e] text-xs uppercase tracking-wider">
                  Actions
                </th>
              </tr>
            </thead>
            <tbody className="divide-y divide-[#21262d]">
              {items.map((item) => (
                <tr key={item.id} className="hover:bg-[#1c2128] transition-colors">
                  <td className="px-5 py-4 font-medium text-[#e6edf3]">{item.item_name}</td>
                  <td className="px-5 py-4">
                    {editItem === item.item_name ? (
                      <input
                        type="number"
                        value={editQty}
                        onChange={(e) =>
                          setEditQty(parseInt(e.target.value) || 0)
                        }
                        min={0}
                        className="w-24 bg-[#0d1117] border border-[#30363d] rounded-md px-2.5 py-1.5 text-sm text-[#e6edf3] focus:outline-none focus:ring-2 focus:ring-[#58a6ff]"
                      />
                    ) : (
                      <span
                        className={
                          item.quantity <= 10
                            ? "text-[#f85149] font-medium"
                            : "text-[#e6edf3]"
                        }
                      >
                        {item.quantity}
                        {item.quantity <= 10 && " ⚠️"}
                      </span>
                    )}
                  </td>
                  <td className="px-5 py-4 text-[#8b949e]">
                    {new Date(item.updated_at).toLocaleDateString()}
                  </td>
                  <td className="px-5 py-4">
                    {editItem === item.item_name ? (
                      <div className="flex gap-2">
                        <button
                          onClick={() => handleUpdate(item.item_name)}
                          disabled={actionLoading}
                          className="px-3 py-1.5 bg-[#238636] text-white rounded-md text-xs font-medium hover:bg-[#2ea043] disabled:opacity-50 transition-colors cursor-pointer"
                        >
                          Save
                        </button>
                        <button
                          onClick={() => setEditItem(null)}
                          className="px-3 py-1.5 text-xs text-[#8b949e] hover:text-[#e6edf3] transition-colors cursor-pointer"
                        >
                          Cancel
                        </button>
                      </div>
                    ) : (
                      <button
                        onClick={() => {
                          setEditItem(item.item_name);
                          setEditQty(item.quantity);
                        }}
                        className="px-3 py-1.5 bg-[#21262d] border border-[#30363d] text-[#e6edf3] rounded-md text-xs hover:bg-[#30363d] transition-colors cursor-pointer"
                      >
                        Edit Stock
                      </button>
                    )}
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
