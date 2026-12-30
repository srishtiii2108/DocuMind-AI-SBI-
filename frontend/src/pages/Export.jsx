
import { motion } from "framer-motion";
import {
  FileSpreadsheet,
  FileText,
  FileJson,
  Download,
  FolderOpen,
  Sparkles,
  CheckCircle2,
} from "lucide-react";

const exportFormats = [
  {
    name: "Excel Workbook",
    extension: ".xlsx",
    description: "Export reconstructed tables into formatted Excel sheets.",
    icon: FileSpreadsheet,
    color: "text-emerald-400",
    bg: "bg-emerald-500/10",
  },
  {
    name: "CSV File",
    extension: ".csv",
    description: "Export structured table data in comma-separated format.",
    icon: FileText,
    color: "text-blue-400",
    bg: "bg-blue-500/10",
  },
  {
    name: "JSON File",
    extension: ".json",
    description: "Export structured data for APIs and further processing.",
    icon: FileJson,
    color: "text-amber-400",
    bg: "bg-amber-500/10",
  },
];

function Export() {
  return (
    <div className="space-y-8">
      <div>
        <p className="text-sm text-purple-300 mb-2">
          Workspace / Export Center
        </p>
        <h1 className="text-3xl font-bold text-white">
          Export Center
        </h1>
        <p className="text-slate-400 mt-2">
          Download reconstructed tables in your preferred format.
        </p>
      </div>

      <div className="bg-gradient-to-r from-[#28143F] to-[#171126] border border-purple-700/30 rounded-2xl p-7">
        <div className="flex items-center gap-3">
          <div className="p-3 rounded-xl bg-purple-500/20">
            <FolderOpen className="text-purple-300" size={24} />
          </div>
          <div>
            <h2 className="text-xl font-semibold text-white">
              Export your processed data
            </h2>
            <p className="text-sm text-purple-200/70 mt-1">
              Choose a format to prepare your reconstructed tables.
            </p>
          </div>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 mt-7">
          {[
            { label: "Available Formats", value: "03" },
            { label: "Export Formats", value: "XLSX / CSV / JSON" },
            { label: "Current Export Status", value: "Ready for integration" },
          ].map((item) => (
            <div key={item.label} className="bg-black/20 rounded-xl p-4">
              <p className="text-xs text-purple-200/70">{item.label}</p>
              <p className="text-lg font-semibold text-white mt-2">
                {item.value}
              </p>
            </div>
          ))}
        </div>
      </div>

      <div>
        <h2 className="text-lg font-semibold text-white mb-4">
          Choose Export Format
        </h2>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-5">
          {exportFormats.map((format, index) => {
            const Icon = format.icon;

            return (
              <motion.div
                key={format.name}
                initial={{ opacity: 0, y: 15 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: index * 0.1 }}
                className="bg-[#171126] border border-purple-900/40 rounded-2xl p-6 hover:border-purple-500/60 transition"
              >
                <div className={`w-12 h-12 rounded-xl ${format.bg} flex items-center justify-center`}>
                  <Icon size={24} className={format.color} />
                </div>

                <h3 className="text-lg font-semibold text-white mt-5">
                  {format.name}
                </h3>

                <p className="text-sm text-slate-400 mt-2 min-h-12">
                  {format.description}
                </p>

                <div className="flex items-center justify-between mt-6">
                  <span className="text-xs text-slate-500">
                    {format.extension}
                  </span>

                  <button
                    disabled
                    className="flex items-center gap-2 px-4 py-2 rounded-lg bg-purple-500/10 text-purple-300/50 text-sm cursor-not-allowed"
                    title="Export integration coming soon"
                  >
                    <Download size={15} />
                    Export
                  </button>
                </div>
              </motion.div>
            );
          })}
        </div>
      </div>

      <div className="bg-[#171126] border border-purple-900/40 rounded-2xl p-6">
        <div className="flex items-center gap-3">
          <CheckCircle2 size={21} className="text-emerald-400" />
          <h2 className="font-semibold text-white">
            Export Pipeline
          </h2>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mt-6">
          {[
            "Select reconstructed tables",
            "Choose output format",
            "Generate downloadable file",
          ].map((step, index) => (
            <div key={step} className="flex items-center gap-3">
              <span className="w-8 h-8 rounded-full bg-purple-500/10 text-purple-300 flex items-center justify-center text-sm">
                {index + 1}
              </span>
              <p className="text-sm text-slate-400">{step}</p>
            </div>
          ))}
        </div>

        <p className="flex items-center gap-2 text-xs text-slate-500 mt-6">
          <Sparkles size={14} className="text-purple-400" />
          Export actions will be enabled after backend integration.
        </p>
      </div>
    </div>
  );
}

export default Export;
