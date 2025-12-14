import React, { useState } from "react";

interface AIModel {
  id: number;
  name: string;
  purpose: string;
  accuracy: number;
  status: "Running" | "Stopped";
  lastUpdated: string;
}

export function AIModelsPage() {
  const [models, setModels] = useState<AIModel[]>([
    {
      id: 1,
      name: "Traffic Density Predictor",
      purpose: "Predict congestion levels",
      accuracy: 92,
      status: "Running",
      lastUpdated: "2 days ago",
    },
    {
      id: 2,
      name: "Accident Detection",
      purpose: "Detect road accidents via camera",
      accuracy: 88,
      status: "Running",
      lastUpdated: "1 week ago",
    },
    {
      id: 3,
      name: "Signal Optimization",
      purpose: "Optimize traffic light timing",
      accuracy: 90,
      status: "Stopped",
      lastUpdated: "3 weeks ago",
    },
  ]);

  const toggleModel = (id: number) => {
    setModels((prev) =>
      prev.map((m) =>
        m.id === id
          ? { ...m, status: m.status === "Running" ? "Stopped" : "Running" }
          : m
      )
    );
  };

  return (
    <div className="p-6">
      <h1 className="text-2xl font-bold mb-6">AI Models Management</h1>

      <div className="bg-white rounded-xl shadow overflow-hidden">
        <table className="w-full text-left">
          <thead className="bg-gray-100 text-sm">
            <tr>
              <th className="p-3">Model</th>
              <th className="p-3">Purpose</th>
              <th className="p-3">Accuracy</th>
              <th className="p-3">Status</th>
              <th className="p-3">Last Updated</th>
              <th className="p-3 text-center">Action</th>
            </tr>
          </thead>
          <tbody>
            {models.map((m) => (
              <tr key={m.id} className="border-t hover:bg-gray-50">
                <td className="p-3 font-medium">{m.name}</td>
                <td className="p-3">{m.purpose}</td>
                <td className="p-3">{m.accuracy}%</td>
                <td className="p-3 font-semibold">
                  {m.status === "Running" ? (
                    <span className="text-green-600">Running</span>
                  ) : (
                    <span className="text-red-600">Stopped</span>
                  )}
                </td>
                <td className="p-3">{m.lastUpdated}</td>
                <td className="p-3 text-center">
                  <button
                    onClick={() => toggleModel(m.id)}
                    className="px-3 py-1 bg-purple-600 text-white rounded hover:bg-purple-700 text-sm"
                  >
                    Toggle
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
