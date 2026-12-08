import React from 'react';
import { Building2 } from 'lucide-react';

export const SelettoreSede = ({ sedi, valore, onChange }) => (
  <label className="flex flex-col sm:flex-row sm:items-center gap-2 bg-white border border-gray-200 rounded-lg px-4 py-3" data-testid="documenti-selettore-sede">
    <span className="flex items-center gap-2 text-sm font-medium text-gray-700"><Building2 size={16} className="text-[#1E4D8C]" /> Concessionaria:</span>
    <select value={valore || ''} onChange={(e) => onChange(e.target.value)} className="flex-1 border border-gray-300 rounded-md px-3 py-2 text-sm focus:border-[#1E4D8C] outline-none" data-testid="documenti-sede-select">
      {sedi.map((s) => (
        <option key={s.id} value={s.id}>{s.is_nazionale ? `${s.nome} - cartelle del Nazionale e comuni` : s.nome}</option>
      ))}
    </select>
  </label>
);

export const ordinaSedi = (sedi) => [...sedi].sort((a, b) => (b.is_nazionale ? 1 : 0) - (a.is_nazionale ? 1 : 0) || a.nome.localeCompare(b.nome));
