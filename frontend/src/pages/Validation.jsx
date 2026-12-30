
import { motion } from "framer-motion";
import {
  ShieldCheck,
  CheckCircle2,
  AlertTriangle,
  XCircle,
  FileText,
  ArrowUpRight,
  Sparkles,
} from "lucide-react";

const validationStats = [
  { label: "Total Validations", value: "186", icon: ShieldCheck },
  { label: "Passed", value: "154", icon: CheckCircle2 },
  { label: "Needs Review", value: "24", icon: AlertTriangle },
  { label: "Failed", value: "08", icon: XCircle },
];

const validationData = [
  {
    name: "Customer Transaction Summary",
    document: "Annual_Financial_Report.pdf",
    check: "Column consistency",
    status: "Passed",
  },
  {
    name: "Quarterly Revenue Breakdown",
    document: "Quarterly_Banking_Report.pdf",
    check: "Data type validation",
    status: "Passed",
  },
  {
    name: "Customer Segmentation Data",
    document: "Customer_Analytics.pdf",
    check: "Missing values",
    status: "Needs Review",
  },
  {
    name: "Regional Performance Table",
    document: "Annual_Financial_Report.pdf",
    check: "Structural validation",
    status: "Failed",
  },
];

function Validation() {
  const statusStyles = {
    Passed: "bg-emerald-500/10 text-emerald-400",
    "Needs Review": "bg-amber-500/10 text-amber-400",
    Failed: "bg-red-500/10 text-red-400",
  };

  return (
    <div className="space-y-8">
      <div>
        <p className="text-sm text-purple-300 mb-2">
          Workspace / Validation
        </p>
        <h1 className="text-3xl font-bold text-white">
          Validation Center
        </h1>
        <p className="text-slate-400 mt-2">
          Monitor table quality, structural consistency and validation issues.
        </p>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-5">
        {validationStats.map((item, index) => {
          const Icon = item.icon;

          return (
            <motion.div
              key={item.label}
              initial={{ opacity: 0, y: 15 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: index * 0.1 }}
              className="bg-[#171126] border border-purple-900/40 rounded-2xl p-5"
            >
              <div className="flex justify-between">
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
        <div className="flex items-center gap-3 mb-6">
          <div className="p-3 rounded-xl bg-purple-500/10">
            <ShieldCheck className="text-purple-400" size={22} />
          </div>
          <div>
            <h2 className="text-lg font-semibold text-white">
              Validation Overview
            </h2>
            <p className="text-sm text-slate-400">
              Sample validation distribution
            </p>
          </div>
        </div>

        <div className="flex h-3 overflow-hidden rounded-full bg-[#0F0A1B]">
          <div className="bg-emerald-400" style={{ width: "82.8%" }} />
          <div className="bg-amber-400" style={{ width: "12.9%" }} />
          <div className="bg-red-400" style={{ width: "4.3%" }} />
        </div>

        <div className="flex flex-wrap gap-6 mt-4 text-sm">
          <span className="flex items-center gap-2 text-slate-400">
            <span className="w-2 h-2 rounded-full bg-emerald-400" />
            Passed
          </span>
          <span className="flex items-center gap-2 text-slate-400">
            <span className="w-2 h-2 rounded-full bg-amber-400" />
            Needs Review
          </span>
          <span className="flex items-center gap-2 text-slate-400">
            <span className="w-2 h-2 rounded-full bg-red-400" />
            Failed
          </span>
        </div>
      </div>

      <div className="bg-[#171126] border border-purple-900/40 rounded-2xl p-6">
        <div className="mb-6">
          <h2 className="text-lg font-semibold text-white">
            Validation Reports
          </h2>
          <p className="text-sm text-slate-400 mt-1">
            Review validation results for processed tables.
          </p>
        </div>

        <div className="space-y-3">
          {validationData.map((item, index) => (
            <motion.div
              key={item.name}
              initial={{ opacity: 0, x: -10 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ delay: index * 0.08 }}
              className="flex flex-col lg:flex-row lg:items-center justify-between gap-4 p-4 rounded-xl bg-[#0F0A1B] border border-purple-900/20"
            >
              <div className="flex items-center gap-3">
                <div className="p-2.5 rounded-lg bg-purple-500/10">
                  <FileText size={19} className="text-purple-400" />
                </div>
                <div>
                  <h3 className="text-sm font-medium text-white">
                    {item.name}
                  </h3>
                  <p className="text-xs text-slate-500 mt-1">
                    {item.document}
                  </p>
                </div>
              </div>

              <div className="flex flex-wrap items-center gap-4 lg:gap-8">
                <span className="text-sm text-slate-400">
                  {item.check}
                </span>
                <span
                  className={`text-xs px-3 py-1.5 rounded-full ${statusStyles[item.status]}`}
                >
                  {item.status}
                </span>
                <ArrowUpRight size={17} className="text-slate-500" />
              </div>
            </motion.div>
          ))}
        </div>

        <div className="flex gap-2 items-center mt-5 text-xs text-slate-500">
          <Sparkles size={14} className="text-purple-400" />
          Sample validation data. Actual results will come from the backend.
        </div>
      </div>
    </div>
  );
}

export default Validation;
