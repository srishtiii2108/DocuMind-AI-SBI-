
import { useNavigate } from "react-router-dom";
import { motion } from "framer-motion";

import {
  FileText,
  Table2,
  Layers3,
  AlertCircle,
  UploadCloud,
  ArrowUpRight,
  Clock3,
  CheckCircle2,
  Sparkles,
  FileSpreadsheet,
} from "lucide-react";

const stats = [
  {
    title: "Documents Processed",
    value: "24",
    change: "+12% this month",
    icon: FileText,
    color: "from-purple-500 to-violet-600",
  },
  {
    title: "Tables Extracted",
    value: "186",
    change: "Across all documents",
    icon: Table2,
    color: "from-pink-500 to-rose-500",
  },
  {
    title: "Tables Reconstructed",
    value: "42",
    change: "Successfully merged",
    icon: Layers3,
    color: "from-fuchsia-500 to-purple-500",
  },
  {
    title: "Needs Review",
    value: "03",
    change: "Requires attention",
    icon: AlertCircle,
    color: "from-amber-500 to-orange-500",
  },
];

const recentDocuments = [
  {
    name: "Annual_Financial_Report.pdf",
    date: "Today, 10:42 AM",
    tables: 12,
    status: "Completed",
  },
  {
    name: "Quarterly_Banking_Report.pdf",
    date: "Yesterday, 4:18 PM",
    tables: 8,
    status: "Completed",
  },
  {
    name: "Customer_Analytics.pdf",
    date: "Yesterday, 11:30 AM",
    tables: 6,
    status: "Under Review",
  },
];

export default function Dashboard() {
  const navigate = useNavigate();

  return (
    <div className="space-y-8">
      {/* Welcome */}
      <motion.section
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5 }}
        className="relative overflow-hidden rounded-3xl border border-purple-500/20 bg-gradient-to-br from-[#26143C] via-[#1B1230] to-[#241027] p-8"
      >
        <div className="pointer-events-none absolute -right-16 -top-24 h-72 w-72 rounded-full bg-purple-500/20 blur-3xl" />
        <div className="pointer-events-none absolute -bottom-28 right-40 h-64 w-64 rounded-full bg-pink-500/10 blur-3xl" />

        <div className="relative z-10 flex flex-col justify-between gap-6 md:flex-row md:items-center">
          <div>
            <div className="mb-4 flex items-center gap-2 text-sm text-purple-300">
              <Sparkles size={16} />
              AI-powered document intelligence
            </div>

            <h1 className="text-3xl font-bold tracking-tight md:text-4xl">
              Welcome to your{" "}
              <span className="bg-gradient-to-r from-purple-300 to-pink-400 bg-clip-text text-transparent">
                workspace.
              </span>
            </h1>

            <p className="mt-3 max-w-xl text-sm leading-6 text-gray-400">
              Extract, reconstruct and validate complex tables from
              multi-page PDF documents with intelligent automation.
            </p>
          </div>

          <button
            onClick={() => navigate("/upload")}
            className="flex shrink-0 items-center justify-center gap-2 rounded-xl bg-gradient-to-r from-purple-600 to-pink-500 px-6 py-3 text-sm font-semibold shadow-lg shadow-purple-900/30 transition hover:scale-[1.03]"
          >
            <UploadCloud size={18} />
            Upload Document
            <ArrowUpRight size={16} />
          </button>
        </div>
      </motion.section>

      {/* Statistics */}
      <section>
        <div className="mb-5">
          <h2 className="text-lg font-semibold">Workspace Overview</h2>
          <p className="mt-1 text-sm text-gray-500">
            A snapshot of your document processing activity.
          </p>
        </div>

        <div className="grid gap-5 sm:grid-cols-2 xl:grid-cols-4">
          {stats.map((stat, index) => {
            const Icon = stat.icon;

            return (
              <motion.div
                key={stat.title}
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: index * 0.1 }}
                className="rounded-2xl border border-white/[0.07] bg-[#151020] p-5 transition duration-300 hover:-translate-y-1 hover:border-purple-500/30"
              >
                <div className="flex items-center justify-between">
                  <div className={`rounded-xl bg-gradient-to-br ${stat.color} p-3`}>
                    <Icon size={20} />
                  </div>

                  <ArrowUpRight size={17} className="text-gray-600" />
                </div>

                <p className="mt-5 text-sm text-gray-400">{stat.title}</p>
                <h3 className="mt-1 text-3xl font-bold tracking-tight">
                  {stat.value}
                </h3>
                <p className="mt-2 text-xs text-gray-500">{stat.change}</p>
              </motion.div>
            );
          })}
        </div>
      </section>

      {/* Recent Documents and Pipeline */}
      <section className="grid gap-6 xl:grid-cols-3">
        <div className="rounded-2xl border border-white/[0.07] bg-[#151020] p-6 xl:col-span-2">
          <div className="mb-6 flex items-center justify-between">
            <div>
              <h2 className="font-semibold">Recent Documents</h2>
              <p className="mt-1 text-xs text-gray-500">
                Your latest processing activity
              </p>
            </div>

            <button
              onClick={() => navigate("/documents")}
              className="text-xs font-medium text-purple-300 hover:text-pink-400"
            >
              View all
            </button>
          </div>

          <div className="space-y-4">
            {recentDocuments.map((doc) => (
              <div
                key={doc.name}
                className="flex flex-col justify-between gap-3 rounded-xl border border-white/5 bg-white/[0.02] p-4 transition hover:bg-white/[0.04] sm:flex-row sm:items-center"
              >
                <div className="flex items-center gap-3">
                  <div className="rounded-xl bg-purple-500/10 p-3 text-purple-300">
                    <FileSpreadsheet size={20} />
                  </div>

                  <div>
                    <p className="text-sm font-medium">{doc.name}</p>
                    <p className="mt-1 flex items-center gap-1 text-xs text-gray-500">
                      <Clock3 size={12} />
                      {doc.date}
                    </p>
                  </div>
                </div>

                <div className="flex items-center gap-4 sm:justify-end">
                  <span className="text-xs text-gray-400">
                    {doc.tables} tables
                  </span>

                  <span
                    className={`flex items-center gap-1.5 rounded-full px-3 py-1 text-xs ${
                      doc.status === "Completed"
                        ? "bg-emerald-500/10 text-emerald-400"
                        : "bg-amber-500/10 text-amber-400"
                    }`}
                  >
                    {doc.status === "Completed" ? (
                      <CheckCircle2 size={12} />
                    ) : (
                      <AlertCircle size={12} />
                    )}
                    {doc.status}
                  </span>
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Pipeline */}
        <div className="rounded-2xl border border-white/[0.07] bg-[#151020] p-6">
          <h2 className="font-semibold">Processing Pipeline</h2>
          <p className="mt-1 text-xs text-gray-500">
            How your documents are processed
          </p>

          <div className="mt-7 space-y-6">
            {[
              "PDF Ingestion",
              "Table Extraction",
              "AI Reconstruction",
              "Validation",
              "Excel Export",
            ].map((step, index) => (
              <div key={step} className="flex items-center gap-3">
                <div className="flex h-8 w-8 items-center justify-center rounded-full border border-purple-500/30 bg-purple-500/10 text-xs font-semibold text-purple-300">
                  {index + 1}
                </div>

                <div>
                  <p className="text-sm font-medium">{step}</p>
                  <p className="mt-0.5 text-xs text-gray-500">
                    Processing stage {index + 1}
                  </p>
                </div>
              </div>
            ))}
          </div>
        </div>
      </section>
    </div>
  );
}
