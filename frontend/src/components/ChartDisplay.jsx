import React from "react";
import { Line, Bar, Pie } from "react-chartjs-2";
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  BarElement,
  ArcElement,
  Title,
  Tooltip,
  Legend,
} from "chart.js";

ChartJS.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  BarElement,
  ArcElement,
  Title,
  Tooltip,
  Legend,
);

export default function ChartDisplay({ data }) {
  // 1. Safety check: Ensure data and data.data exist
  if (!data || !data.data || data.data.length === 0) {
    return (
      <div className="h-full flex items-center justify-center text-slate-400 italic">
        No visual data available for this query.
      </div>
    );
  }

  const sampleRow = data.data[0] || {};

  // 2. Metric discovery logic
  const possibleMetrics = [
    "total_cases",
    "total_deaths",
    "vaccinated_population",
    "recovery_rate",
    "cases",
    "value",
  ];

  const metricKey =
    Object.keys(sampleRow).find((key) => possibleMetrics.includes(key)) ||
    Object.keys(sampleRow).find(
      (key) =>
        typeof sampleRow[key] === "number" &&
        !["year", "id", "session_id"].includes(key.toLowerCase()),
    );

  // 3. Label discovery logic
// 3. Label discovery logic (Context-Aware)
const getLabel = (d) => {
  const totalEntries = data.data.length;
  
  // Check if we are comparing DIFFERENT diseases in the SAME year
  // Example: HIV vs Tuberculosis in 2020 (cite: image_64fbc0.png)
  const uniqueDiseases = new Set(data.data.map(item => item.disease_name)).size;
  const uniqueYears = new Set(data.data.map(item => item.year)).size;

  if (uniqueDiseases > 1 && uniqueYears === 1) {
    // If comparing multiple diseases for one year, show the disease names
    return d.disease_name || "Item";
  }

  // If we are looking at a trend over time for ONE disease
  // Example: TB in Afar from 2015-2022 (cite: image_655a15.png)
  if (uniqueYears > 1) {
    return d.year || "N/A";
  }

  // Default fallback
  return d.disease_name || d.region_name || d.year || "Item";
};

  const chartData = {
    labels: data.data.map(getLabel),
    datasets: [
      {
        label: data.metric || metricKey || "Value",
        data: data.data.map((d) => d[metricKey] ?? 0),
        backgroundColor: [
          "rgba(59, 130, 246, 0.8)", // blue
          "rgba(16, 185, 129, 0.8)", // green
          "rgba(245, 158, 11, 0.8)", // amber
          "rgba(239, 68, 68, 0.8)", // red
          "rgba(139, 92, 246, 0.8)", // violet
        ],
        borderColor: "#3b82f6",
        borderWidth: data.suggested_chart === "line" ? 3 : 1,
        tension: 0.3, // Smooth lines
        fill: data.suggested_chart === "line" ? false : true,
      },
    ],
  };

  const options = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      legend: {
        display: data.suggested_chart === "pie",
        position: "bottom",
      },
      title: {
        display: false, // We already show the title in AnalysisStage.jsx
      },
      tooltip: {
        backgroundColor: "#1e293b",
        padding: 12,
        titleFont: { size: 14, weight: "bold" },
        bodyFont: { size: 13 },
        cornerRadius: 8,
      },
    },
    scales:
      data.suggested_chart !== "pie"
        ? {
            y: {
              beginAtZero: true,
              grid: { color: "#f1f5f9" },
              ticks: { color: "#64748b" },
            },
            x: {
              grid: { display: false },
              ticks: { color: "#64748b" },
            },
          }
        : {},
  };

  // 4. Render Chart
  const renderChart = () => {
    switch (data.suggested_chart) {
      case "line":
        return <Line data={chartData} options={options} />;
      case "pie":
        return <Pie data={chartData} options={options} />;
      default:
        return <Bar data={chartData} options={options} />;
    }
  };

  return <div className="h-full w-full">{renderChart()}</div>;
}
