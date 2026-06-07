import React, { useState, useEffect } from 'react';

export default function ScoreGauge({ score, size = 'lg', type = 'risk', label }) {
  const [animatedScore, setAnimatedScore] = useState(0);

  useEffect(() => {
    let start = 0;
    const duration = 1200;
    const startTime = Date.now();
    
    const animate = () => {
      const elapsed = Date.now() - startTime;
      const progress = Math.min(elapsed / duration, 1);
      // Ease out cubic
      const eased = 1 - Math.pow(1 - progress, 3);
      setAnimatedScore(Math.round(start + (score - start) * eased));
      
      if (progress < 1) {
        requestAnimationFrame(animate);
      }
    };
    
    requestAnimationFrame(animate);
  }, [score]);

  // Color based on score and type
  const getColor = (s) => {
    if (type === 'compliance') {
      // Compliance: high = green, low = red
      if (s >= 70) return { stroke: '#16a34a', text: 'text-green-500', bg: 'bg-green-500/10', glow: 'shadow-green-500/20' };
      if (s >= 40) return { stroke: '#d97706', text: 'text-amber-500', bg: 'bg-amber-500/10', glow: 'shadow-amber-500/20' };
      return { stroke: '#dc2626', text: 'text-red-500', bg: 'bg-red-500/10', glow: 'shadow-red-500/20' };
    }
    // Risk: high score = dangerous (red), low = safe (green)
    if (s >= 70) return { stroke: '#dc2626', text: 'text-red-500', bg: 'bg-red-500/10', glow: 'shadow-red-500/20' };
    if (s >= 40) return { stroke: '#d97706', text: 'text-amber-500', bg: 'bg-amber-500/10', glow: 'shadow-amber-500/20' };
    return { stroke: '#16a34a', text: 'text-green-500', bg: 'bg-green-500/10', glow: 'shadow-green-500/20' };
  };

  // Get gradient stops for a more polished look
  const getGradientId = () => `gauge-gradient-${type}-${size}`;

  const color = getColor(score);
  const radius = size === 'lg' ? 70 : size === 'md' ? 55 : 40;
  const circumference = 2 * Math.PI * radius;
  const progress = (animatedScore / 100) * circumference;
  const svgSize = size === 'lg' ? 180 : size === 'md' ? 140 : 110;
  const center = svgSize / 2;
  const strokeWidth = size === 'lg' ? 10 : size === 'md' ? 8 : 7;

  const displayLabel = label || (type === 'compliance' ? 'Compliance Score' : 'Risk Score');

  return (
    <div className={`flex flex-col items-center ${color.bg} rounded-xl p-4 animate-fade-in-up`}>
      <div className="relative">
        <svg width={svgSize} height={svgSize} className="transform -rotate-90">
          <defs>
            <linearGradient id={getGradientId()} x1="0%" y1="0%" x2="100%" y2="0%">
              <stop offset="0%" stopColor={color.stroke} stopOpacity="0.7" />
              <stop offset="100%" stopColor={color.stroke} stopOpacity="1" />
            </linearGradient>
          </defs>
          {/* Background circle */}
          <circle
            cx={center}
            cy={center}
            r={radius}
            fill="none"
            stroke="#1f2937"
            strokeWidth={strokeWidth}
          />
          {/* Progress circle with gradient */}
          <circle
            cx={center}
            cy={center}
            r={radius}
            fill="none"
            stroke={`url(#${getGradientId()})`}
            strokeWidth={strokeWidth}
            strokeDasharray={circumference}
            strokeDashoffset={circumference - progress}
            strokeLinecap="round"
            className="transition-all duration-1000 ease-out"
            style={{ filter: `drop-shadow(0 0 6px ${color.stroke}40)` }}
          />
        </svg>
        <div 
          className="absolute inset-0 flex flex-col items-center justify-center"
        >
          <span className={`${size === 'lg' ? 'text-4xl' : size === 'md' ? 'text-3xl' : 'text-2xl'} font-bold ${color.text} animate-count-up`}>
            {animatedScore}
          </span>
          <span className={`${size === 'lg' ? 'text-xs' : 'text-[10px]'} text-gray-400`}>
            /100
          </span>
        </div>
      </div>
      <p className={`mt-1 ${size === 'lg' ? 'text-sm' : 'text-xs'} text-gray-400 font-medium`}>
        {displayLabel}
      </p>
    </div>
  );
}

// Loading skeleton for the gauge
export function ScoreGaugeSkeleton({ size = 'lg' }) {
  const svgSize = size === 'lg' ? 180 : size === 'md' ? 140 : 110;
  return (
    <div className="flex flex-col items-center bg-gray-800/50 rounded-xl p-4 animate-pulse">
      <div className="skeleton" style={{ width: svgSize, height: svgSize, borderRadius: '50%' }} />
      <div className="skeleton mt-2 h-4 w-24" />
    </div>
  );
}
