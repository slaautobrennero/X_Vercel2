import React, { useState } from 'react';
import axios from 'axios';
import { X } from 'lucide-react';
import { hasRole } from '../../lib/utils';

const API = `${process.env.REACT_APP_BACKEND_URL}/api`;

export const NuovaCartellaDialog = ({ user, sede, onClose, onCreated }) => {
  const isSuper = hasRole(user, 'superadmin');
  const perNazionale = !!sede?.is_nazionale;
  const [nome, setNome] = useState('');
  const [ambito, setAmbito] = useState('tutte');
  const [errore, setErrore] = useState('');
  const [busy, setBusy] = useState(false);

  const crea = async (e) => {
    e.preventDefault();
    setBusy(true); setErrore('');
    let payload = { nome, ambito: 'sede' };
    if (perNazionale) payload = { nome, ambito };
    else if (isSuper && sede) payload = { nome, ambito: 'sede', sede_id: sede.id };
    try {
      await axios.post(`${API}/cartelle`, payload);
      onCreated();
    } catch (err) {
      const d = err.response?.data?.detail;
      setErrore(typeof d === 'string' ? d : 'Nome non valido');
    } finally { setBusy(false); }
  };

  return (
    <div className="fixed inset-0 bg-black/50 z-50 flex items-center justify-center p-4" data-testid="nuova-cartella-dialog">
      <form onSubmit={crea} className="bg-white rounded-lg w-full max-w-md">
        <div className="flex items-center justify-between px-6 py-4 border-b border-gray-200">
          <h2 className="text-lg font-semibold text-gray-900">Nuova cartella</h2>
          <button type="button" onClick={onClose} className="text-gray-400 hover:text-gray-600"><X size={20} /></button>
        </div>
        <div className="p-6 space-y-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Nome cartella *</label>
            <input value={nome} onChange={(e) => setNome(e.target.value)} required maxLength={60}
              className="w-full border border-gray-300 rounded-md px-4 py-2 focus:border-[#1E4D8C] outline-none" data-testid="nuova-cartella-nome-input" />
          </div>
          {perNazionale ? (
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Per chi è</label>
              <select value={ambito} onChange={(e) => setAmbito(e.target.value)} className="w-full border border-gray-300 rounded-md px-4 py-2" data-testid="nuova-cartella-ambito-select">
                <option value="tutte">Tutte le concessionarie (cartella comune)</option>
                <option value="nazionale">Solo Sede Nazionale</option>
              </select>
            </div>
          ) : (
            <p className="text-sm text-gray-600" data-testid="nuova-cartella-sede">La cartella sarà creata per <b>{sede ? sede.nome : 'la tua concessionaria'}</b>.</p>
          )}
          {errore && <p className="text-sm text-red-600" data-testid="nuova-cartella-error">{errore}</p>}
        </div>
        <div className="flex justify-end gap-3 px-6 pb-6">
          <button type="button" onClick={onClose} className="px-4 py-2 text-gray-700 hover:bg-gray-100 rounded-md transition-colors">Annulla</button>
          <button type="submit" disabled={busy} className="px-4 py-2 bg-[#1E4D8C] hover:bg-[#163A6A] text-white rounded-md transition-colors disabled:opacity-50" data-testid="nuova-cartella-submit">Crea</button>
        </div>
      </form>
    </div>
  );
};
