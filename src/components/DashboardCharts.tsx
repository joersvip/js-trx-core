import React from 'react';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, AreaChart, Area, BarChart, Bar } from 'recharts';

export const ProfitCurveChart = ({ data }: { data: any[] }) => (
  <div className="h-64 w-full bg-zinc-950 p-4 rounded-lg border border-zinc-800">
    <h3 className="text-xs font-bold uppercase text-zinc-500 mb-2">Profit Curve</h3>
    <ResponsiveContainer width="100%" height="100%">
      <AreaChart data={data}>
        <CartesianGrid strokeDasharray="3 3" stroke="#27272a" />
        <XAxis dataKey="time" hide />
        <YAxis stroke="#52525b" fontSize={10} />
        <Tooltip contentStyle={{ backgroundColor: '#18181b', borderColor: '#27272a' }} />
        <Area type="monotone" dataKey="profit" stroke="#10b981" fill="#10b981" fillOpacity={0.2} />
      </AreaChart>
    </ResponsiveContainer>
  </div>
);

export const PerformanceChart = ({ data }: { data: any[] }) => (
  <div className="h-64 w-full bg-zinc-950 p-4 rounded-lg border border-zinc-800">
    <h3 className="text-xs font-bold uppercase text-zinc-500 mb-2">Performance (Win Rate)</h3>
    <ResponsiveContainer width="100%" height="100%">
      <BarChart data={data}>
        <CartesianGrid strokeDasharray="3 3" stroke="#27272a" />
        <XAxis dataKey="day" hide />
        <YAxis stroke="#52525b" fontSize={10} />
        <Tooltip contentStyle={{ backgroundColor: '#18181b', borderColor: '#27272a' }} />
        <Bar dataKey="win" fill="#3b82f6" />
        <Bar dataKey="loss" fill="#ef4444" />
      </BarChart>
    </ResponsiveContainer>
  </div>
);
