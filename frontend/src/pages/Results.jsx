
import { useState } from "react";
import { motion } from "framer-motion";
import {
  Table2,
  Search,
  Download,
  ChevronDown,
  FileText,
  Layers3,
  Eye,
  Sparkles,
} from "lucide-react";

const sampleTables = [
  {
    id: 1,
    name: "Customer Transaction Summary",
    source: "Annual_Financial_Report.pdf",
    pages: "Page 4–6",
    rows: 12,
    columns: 5,
    type: "Reconstructed",
    confidence: "98%",
  },
  {
    id: 2,
    name: "Quarterly Revenue Breakdown",
    source: "Quarterly_Banking_Report.pdf",
    pages: "Page 8–9",
    rows: 8,
    columns: 4,
    type: "Extracted",
    confidence: "96%",
  },
  {
    id: 3,
    name: "Customer Segmentation Data",
    source: "Customer_Analytics.pdf",
    pages: "Page 3–5",
    rows: 15,
    columns: 6,
    type: "Reconstructed",
    confidence: "91%",
  },
];

function Results() {
  const [search, setSearch] = useState("");
  const [activeTab, setActiveTab] = useState("All Tables");

  const filteredTables = sampleTables.filter((table) => {
    const matchesSearch =
      table.name.toLowerCase().includes(search.toLowerCase()) ||
      table.source.toLowerCase().includes(search.toLowerCase());

    const matchesTab =
      activeTab === "All Tables" || table.type === activeTab;

    return matchesSearch && matchesTab;
  });

  return (
    <div className="space-y-8">
      <div>
        <p className="text-sm text-purple-300 mb-2">Workspace / Results Explorer</p>
        <h1 className="text-3xl font-bold text-white">Results Explorer</h1>
        <p className="text-slate-400 mt-2">
          Explore extracted tables and reconstructed multi-page data.
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-5">
        {[
          { label: "Total Tables", value: "186", icon: Table2 },
          { label: "Reconstructed", value: "42", icon: Layers3 },
          { label: "Source Documents", value: "24", icon: FileText },
        ].map((item, index) => {
          const Icon = item.icon;

          return (
            <motion.div
              key={item.label}
              initial={{ opacity: 0, y: 15 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: index * 0.1 }}
              className="bg-[#171126] border border-purple-900/40 rounded-2xl p-5"
            >
              <div className="flex justify-between items-center">
                <p className="text-sm text-slate-400">{item.label}</p>
                <Icon size={20} className="text-purple-400" />
              </div>
              <h2 className="text-3xl font-bold text-white mt-4">
                {item.value}
              </h2>
            </motion.div>
          );
        })}
      </div>

      <div className="bg-[#171126] border border-purple-900/40 rounded-2xl p-6">
        <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-4">
          <div>
            <h2 className="text-lg font-semibold text-white">Extracted Tables</h2>
            <p className="text-sm text-slate-400 mt-1">
              Browse and search your processed table data.
            </p>
          </div>

          <div className="relative w-full lg:w-72">
            <Search size={17} className="absolute left-3 top-3 text-slate-500" />
            <input
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="Search tables or documents..."
              className="w-full bg-[#0F0A1B] border border-purple-900/50 rounded-xl py-2.5 pl-10 pr-4 text-sm text-white outline-none focus:border-purple-500"
            />
          </div>
        </div>

        <div className="flex gap-3 mt-6 border-b border-purple-900/40">
          {["All Tables", "Extracted", "Reconstructed"].map((tab) => (
            <button
              key={tab}
              onClick={() => setActiveTab(tab)}
              className={`pb-3 px-2 text-sm transition ${
                activeTab === tab
                  ? "text-pink-400 border-b-2 border-pink-400"
                  : "text-slate-400 hover:text-white"
              }`}
            >
              {tab}
            </button>
          ))}
        </div>

        <div className="overflow-x-auto mt-5">
          <table className="w-full text-left min-w-[750px]">
            <thead>
              <tr className="text-xs text-slate-500 border-b border-purple-900/40">
                <th className="py-4 font-medium">TABLE NAME</th>
                <th className="py-4 font-medium">SOURCE DOCUMENT</th>
                <th className="py-4 font-medium">PAGES</th>
                <th className="py-4 font-medium">DIMENSIONS</th>
                <th className="py-4 font-medium">TYPE</th>
                <th className="py-4 font-medium">CONFIDENCE</th>
                <th className="py-4 font-medium">ACTION</th>
              </tr>
            </thead>

            <tbody>
              {filteredTables.map((table) => (
                <tr
                  key={table.id}
                  className="border-b border-purple-900/20 hover:bg-purple-500/5"
                >
                  <td className="py-5 text-sm text-white font-medium">
                    {table.name}
                  </td>
                  <td className="py-5 text-sm text-slate-400">
                    {table.source}
                  </td>
                  <td className="py-5 text-sm text-slate-400">
                    {table.pages}
                  </td>
                  <td className="py-5 text-sm text-slate-400">
                    {table.rows} × {table.columns}
                  </td>
                  <td className="py-5">
                    <span className="text-xs px-2.5 py-1 rounded-full bg-purple-500/10 text-purple-300">
                      {table.type}
                    </span>
                  </td>
                  <td className="py-5 text-sm text-emerald-400">
                    {table.confidence}
                  </td>
                  <td className="py-5">
                    <button
                      title="Preview coming soon"
                      className="text-purple-300 hover:text-pink-400"
                    >
                      <Eye size={18} />
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>

          {filteredTables.length === 0 && (
            <div className="text-center py-12 text-slate-500">
              No matching tables found.
            </div>
          )}
        </div>

        <div className="mt-5 flex items-center gap-2 text-xs text-slate-500">
          <Sparkles size={14} className="text-purple-400" />
          Currently displaying sample data. Live extraction results will be
          connected after backend API integration.
        </div>
      </div>
    </div>
  );
}

export default Results;
