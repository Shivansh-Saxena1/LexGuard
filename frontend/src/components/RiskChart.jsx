import { useMemo } from 'react';
import {
  PieChart,
  Pie,
  Cell,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
  RadarChart,
  Radar,
  PolarGrid,
  PolarAngleAxis,
  PolarRadiusAxis,
} from 'recharts';
import { RISK_LEVELS, CLAUSE_CATEGORIES, getScoreColor } from '../utils/constants';

const RISK_COLORS = {
  CRITICAL: '#dc2626',
  HIGH: '#ea580c',
  MEDIUM: '#eab308',
  LOW: '#16a34a',
  MISSING: '#7c3aed',
};

const CustomTooltip = ({ active, payload, label }) => {
  if (!active || !payload) return null;
  return (
    <div className="rounded-lg border border-gray-200 bg-white px-3 py-2 shadow-card dark:border-gray-700 dark:bg-gray-800">
      <p className="text-xs font-semibold text-gray-700 dark:text-gray-300">
        {label || payload[0]?.name}
      </p>
      {payload.map((entry, idx) => (
        <p key={idx} className="text-xs" style={{ color: entry.color }}>
          {entry.name}: {entry.value}
        </p>
      ))}
    </div>
  );
};

export default function RiskChart({ clauses = [], missingClauses = [], riskScore = 0 }) {
  const pieData = useMemo(() => {
    const counts = { CRITICAL: 0, HIGH: 0, MEDIUM: 0, LOW: 0 };
    clauses.forEach((c) => {
      if (counts[c.risk_level] !== undefined) {
        counts[c.risk_level]++;
      }
    });
    if (missingClauses.length > 0) {
      counts.MISSING = missingClauses.length;
    }
    return Object.entries(counts)
      .filter(([, count]) => count > 0)
      .map(([level, count]) => ({
        name: RISK_LEVELS[level]?.label || level,
        value: count,
        color: RISK_COLORS[level],
      }));
  }, [clauses, missingClauses]);

  const categoryData = useMemo(() => {
    const categoryScores = {};
    clauses.forEach((c) => {
      const cat = c.category || 'general';
      if (!categoryScores[cat]) {
        categoryScores[cat] = { total: 0, count: 0 };
      }
      categoryScores[cat].total += c.risk_score || 0;
      categoryScores[cat].count += 1;
    });
    return Object.entries(categoryScores)
      .map(([cat, { total, count }]) => ({
        category: CLAUSE_CATEGORIES[cat]?.label || cat,
        avgScore: Math.round(total / count),
        count,
      }))
      .sort((a, b) => b.avgScore - a.avgScore)
      .slice(0, 8);
  }, [clauses]);

  const radarData = useMemo(() => {
    const categories = {};
    clauses.forEach((c) => {
      const cat = c.category || 'general';
      if (!categories[cat]) {
        categories[cat] = [];
      }
      categories[cat].push(c.risk_score || 0);
    });
    return Object.entries(categories)
      .slice(0, 6)
      .map(([cat, scores]) => ({
        category: CLAUSE_CATEGORIES[cat]?.label || cat,
        score: Math.round(scores.reduce((a, b) => a + b, 0) / scores.length),
      }));
  }, [clauses]);

  if (clauses.length === 0) {
    return (
      <div className="card p-8 text-center">
        <p className="text-gray-500 dark:text-gray-400">No clause data available for charts.</p>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Risk Level Distribution - Pie Chart */}
      <div className="card p-6">
        <h3 className="mb-4 text-base font-bold text-brand-navy dark:text-white">
          Risk Level Distribution
        </h3>
        <div className="flex flex-col items-center lg:flex-row lg:items-start lg:gap-8">
          <div className="h-64 w-full max-w-sm">
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie
                  data={pieData}
                  cx="50%"
                  cy="50%"
                  innerRadius={60}
                  outerRadius={100}
                  paddingAngle={3}
                  dataKey="value"
                  stroke="none"
                >
                  {pieData.map((entry, index) => (
                    <Cell key={index} fill={entry.color} />
                  ))}
                </Pie>
                <Tooltip content={<CustomTooltip />} />
              </PieChart>
            </ResponsiveContainer>
          </div>
          <div className="mt-4 flex flex-wrap gap-3 lg:mt-0">
            {pieData.map((entry, idx) => (
              <div key={idx} className="flex items-center gap-2">
                <div
                  className="h-3 w-3 rounded-full"
                  style={{ backgroundColor: entry.color }}
                />
                <span className="text-sm text-gray-600 dark:text-gray-400">
                  {entry.name}: <strong>{entry.value}</strong>
                </span>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Risk by Category - Bar Chart */}
      <div className="card p-6">
        <h3 className="mb-4 text-base font-bold text-brand-navy dark:text-white">
          Average Risk Score by Category
        </h3>
        <div className="h-80">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart
              data={categoryData}
              layout="vertical"
              margin={{ top: 5, right: 30, left: 100, bottom: 5 }}
            >
              <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
              <XAxis
                type="number"
                domain={[0, 100]}
                tick={{ fontSize: 12, fill: '#94a3b8' }}
              />
              <YAxis
                type="category"
                dataKey="category"
                tick={{ fontSize: 11, fill: '#64748b' }}
                width={95}
              />
              <Tooltip content={<CustomTooltip />} />
              <Bar dataKey="avgScore" name="Avg Risk Score" radius={[0, 4, 4, 0]} maxBarSize={20}>
                {categoryData.map((entry, index) => (
                  <Cell
                    key={index}
                    fill={getScoreColor(entry.avgScore)}
                  />
                ))}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Risk Radar Chart */}
      {radarData.length >= 3 && (
        <div className="card p-6">
          <h3 className="mb-4 text-base font-bold text-brand-navy dark:text-white">
            Category Risk Heatmap
          </h3>
          <div className="h-80">
            <ResponsiveContainer width="100%" height="100%">
              <RadarChart cx="50%" cy="50%" outerRadius="70%" data={radarData}>
                <PolarGrid stroke="#e2e8f0" />
                <PolarAngleAxis
                  dataKey="category"
                  tick={{ fontSize: 11, fill: '#64748b' }}
                />
                <PolarRadiusAxis
                  angle={30}
                  domain={[0, 100]}
                  tick={{ fontSize: 10, fill: '#94a3b8' }}
                />
                <Radar
                  name="Risk Score"
                  dataKey="score"
                  stroke={getScoreColor(riskScore)}
                  fill={getScoreColor(riskScore)}
                  fillOpacity={0.2}
                  strokeWidth={2}
                />
                <Tooltip content={<CustomTooltip />} />
              </RadarChart>
            </ResponsiveContainer>
          </div>
        </div>
      )}
    </div>
  );
}
