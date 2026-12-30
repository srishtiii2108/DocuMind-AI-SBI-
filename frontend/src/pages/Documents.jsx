
import { useMemo, useState } from "react";
import { motion } from "framer-motion";
import {
  Search,
  FileText,
  FileSpreadsheet,
  Clock3,
  CheckCircle2,
  AlertCircle,
  MoreHorizontal,
  Filter,
  UploadCloud,
  ArrowUpRight,
  CalendarDays,
  Table2,
} from "lucide-react";
import { useNavigate } from "react-router-dom";

const documentsData = [
  {
    id: 1,
    name: "Annual_Financial_Report.pdf",
    date: "21 Dec 2026",
    time: "10:42 AM",
    tables: 12,
    status: "Completed",
    size: "2.4 MB",
  },
  {
    id: 2,
    name: "Quarterly_Banking_Report.pdf",
    date: "20 Dec 2026",
    time: "04:18 PM",
    tables: 8,
    status: "Completed",
    size: "1.8 MB",
  },
  {
    id: 3,
    name: "Customer_Analytics.pdf",
    date: "20 Dec 2026",
    time: "11:30 AM",
    tables: 6,
    status: "Under Review",
    size: "3.1 MB",
  },
  {
    id: 4,
    name: "Balance_Sheet_2026.pdf",
    date: "19 Dec 2026",
    time: "02:15 PM",
    tables: 15,
    status: "Completed",
    size: "4.2 MB",
  },
  {
    id: 5,
    name: "Scanned_Banking_Records.pdf",
    date: "18 Dec 2026",
    time: "09:45 AM",
    tables: 9,
    status: "Processing Failed",
    size: "5.6 MB",
  },
];

const statusStyles = {
  Completed: "bg-emerald-500/10 text-emerald-400",
  "Under Review": "bg-amber-500/10 text-amber-400",
  "Processing Failed": "bg-red-500/10 text-red-400",
};

export default function Documents() {
  const navigate = useNavigate();

  const [search, setSearch] = useState("");
  const [filter, setFilter] = useState("All");

  const filteredDocuments = useMemo(() => {
    return documentsData.filter((doc) => {
      const matchesSearch = doc.name
        .toLowerCase()
        .includes(search.toLowerCase());

      const matchesFilter =
        filter === "All" || doc.status === filter;

      return matchesSearch && matchesFilter;
    });
  }, [search, filter]);

  const completed = documentsData.filter(
    (doc) => doc.status === "Completed"
  ).length;

  return (
    <div className="space-y-8">

      {/* Header */}
      <motion.div
        initial={{ opacity: 0, y: 15 }}
        animate={{ opacity: 1, y: 0 }}
        className="flex flex-col justify-between gap-5 sm:flex-row sm:items-center"
      >
        <div>
          <div className="mb-2 flex items-center gap-2 text-sm text-purple-300">
            <FileText size={16} />
            Document Management
          </div>

          <h1 className="text-3xl font-bold">
            My <span className="bg-gradient-to-r from-purple-300 to-pink-400 bg-clip-text text-transparent">Documents</span>
          </h1>

          <p className="mt-2 text-sm text-gray-500">
            Manage, search and track your processed PDF documents.
          </p>
        </div>

        <button
          onClick={() => navigate("/upload")}
          className="flex items-center justify-center gap-2 rounded-xl bg-gradient-to-r from-purple-600 to-pink-500 px-5 py-3 text-sm font-semibold shadow-lg shadow-purple-900/20 transition hover:scale-[1.02]"
        >
          <UploadCloud size={18} />
          Upload New PDF
        </button>
      </motion.div>

      {/* Summary cards */}
      <div className="grid gap-4 sm:grid-cols-3">
        {[
          {
            label: "Total Documents",
            value: documentsData.length,
            icon: FileText,
            color: "text-purple-300 bg-purple-500/10",
          },
          {
            label: "Completed",
            value: completed,
            icon: CheckCircle2,
            color: "text-emerald-400 bg-emerald-500/10",
          },
          {
            label: "Total Tables",
            value: documentsData.reduce((sum, doc) => sum + doc.tables, 0),
            icon: Table2,
            color: "text-pink-300 bg-pink-500/10",
          },
        ].map((item, index) => {
          const Icon = item.icon;

          return (
            <motion.div
              key={item.label}
              initial={{ opacity: 0, y: 15 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: index * 0.1 }}
              className="rounded-2xl border border-white/[0.07] bg-[#151020] p-5"
            >
              <div className="flex items-center justify-between">
                <p className="text-sm text-gray-400">{item.label}</p>
                <div className={`rounded-xl p-2.5 ${item.color}`}>
                  <Icon size={19} />
                </div>
              </div>

              <h2 className="mt-4 text-3xl font-bold">{item.value}</h2>
            </motion.div>
          );
        })}
      </div>

      {/* Document list */}
      <section className="rounded-2xl border border-white/[0.07] bg-[#151020] p-5 md:p-6">

        <div className="mb-6 flex flex-col justify-between gap-4 lg:flex-row lg:items-center">
          <div>
            <h2 className="font-semibold">All Documents</h2>
            <p className="mt-1 text-xs text-gray-500">
              {filteredDocuments.length} documents found
            </p>
          </div>

          <div className="flex flex-col gap-3 sm:flex-row">
            <div className="flex items-center gap-2 rounded-xl border border-white/10 bg-white/[0.03] px-3 py-2.5 sm:w-64">
              <Search size={17} className="text-gray-500" />

              <input
                type="text"
                value={search}
                onChange={(e) => setSearch(e.target.value)}
                placeholder="Search documents..."
                className="w-full bg-transparent text-sm outline-none placeholder:text-gray-600"
              />
            </div>

            <div className="flex items-center gap-2 rounded-xl border border-white/10 bg-white/[0.03] px-3">
              <Filter size={16} className="text-purple-300" />

              <select
                value={filter}
                onChange={(e) => setFilter(e.target.value)}
                className="bg-transparent py-2.5 text-sm text-gray-300 outline-none"
              >
                <option value="All" className="bg-[#151020]">All Status</option>
                <option value="Completed" className="bg-[#151020]">Completed</option>
                <option value="Under Review" className="bg-[#151020]">Under Review</option>
                <option value="Processing Failed" className="bg-[#151020]">Failed</option>
              </select>
            </div>
          </div>
        </div>

        {/* Table */}
        <div className="overflow-x-auto">
          <table className="w-full min-w-[700px] text-left">
            <thead>
              <tr className="border-b border-white/10 text-xs uppercase tracking-wider text-gray-500">
                <th className="pb-4 font-medium">Document</th>
                <th className="pb-4 font-medium">Date</th>
                <th className="pb-4 font-medium">Tables</th>
                <th className="pb-4 font-medium">Size</th>
                <th className="pb-4 font-medium">Status</th>
                <th className="pb-4 text-right font-medium">Action</th>
              </tr>
            </thead>

            <tbody>
              {filteredDocuments.map((doc, index) => (
                <motion.tr
                  key={doc.id}
                  initial={{ opacity: 0, y: 8 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ delay: index * 0.05 }}
                  className="border-b border-white/5 transition hover:bg-white/[0.025]"
                >
                  <td className="py-5">
                    <div className="flex items-center gap-3">
                      <div className="rounded-xl bg-purple-500/10 p-2.5 text-purple-300">
                        <FileSpreadsheet size={19} />
                      </div>

                      <div>
                        <p className="text-sm font-medium">{doc.name}</p>
                        <p className="mt-1 text-xs text-gray-500">
                          PDF Document
                        </p>
                      </div>
                    </div>
                  </td>

                  <td className="py-5">
                    <div className="flex items-center gap-2 text-sm text-gray-400">
                      <CalendarDays size={14} />
                      {doc.date}
                    </div>
                    <p className="mt-1 pl-6 text-xs text-gray-600">
                      {doc.time}
                    </p>
                  </td>

                  <td className="py-5 text-sm text-gray-300">
                    {doc.tables}
                  </td>

                  <td className="py-5 text-sm text-gray-400">
                    {doc.size}
                  </td>

                  <td className="py-5">
                    <span className={`inline-flex items-center gap-1.5 rounded-full px-3 py-1.5 text-xs ${statusStyles[doc.status]}`}>
                      {doc.status === "Completed" ? (
                        <CheckCircle2 size={13} />
                      ) : doc.status === "Under Review" ? (
                        <Clock3 size={13} />
                      ) : (
                        <AlertCircle size={13} />
                      )}
                      {doc.status}
                    </span>
                  </td>

                  <td className="py-5 text-right">
                    <button
                      title="Document details coming soon"
                      className="rounded-lg p-2 text-gray-500 transition hover:bg-purple-500/10 hover:text-purple-300"
                    >
                      <MoreHorizontal size={19} />
                    </button>
                  </td>
                </motion.tr>
              ))}
            </tbody>
          </table>
        </div>

        {filteredDocuments.length === 0 && (
          <div className="py-12 text-center">
            <FileText size={32} className="mx-auto mb-3 text-gray-600" />
            <p className="text-sm font-medium">No documents found</p>
            <p className="mt-1 text-xs text-gray-500">
              Try changing your search or status filter.
            </p>
          </div>
        )}
      </section>

      {/* Footer note */}
      <div className="flex items-center gap-2 text-xs text-gray-500">
        <Clock3 size={14} />
        Document history currently uses sample data.
      </div>

    </div>
  );
}
