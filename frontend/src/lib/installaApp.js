import { useEffect, useState } from 'react';

// Il browser lancia "beforeinstallprompt" una sola volta, spesso prima che React monti i componenti
let eventoInstallazione = null;
const ascoltatori = new Set();
const avvisa = () => ascoltatori.forEach((fn) => fn());

if (typeof window !== 'undefined') {
  window.addEventListener('beforeinstallprompt', (e) => { e.preventDefault(); eventoInstallazione = e; avvisa(); });
  window.addEventListener('appinstalled', () => { eventoInstallazione = null; avvisa(); });
}

const giaInstallata = () =>
  window.matchMedia?.('(display-mode: standalone)').matches || window.navigator.standalone === true;

export const isIOS = () =>
  /iphone|ipad|ipod/i.test(navigator.userAgent) || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1);

export const useInstallaApp = () => {
  const [, aggiorna] = useState(0);
  useEffect(() => {
    const fn = () => aggiorna((n) => n + 1);
    ascoltatori.add(fn);
    return () => ascoltatori.delete(fn);
  }, []);
  const installa = async () => {
    if (!eventoInstallazione) return false;
    eventoInstallazione.prompt();
    const { outcome } = await eventoInstallazione.userChoice;
    if (outcome === 'accepted') eventoInstallazione = null;
    avvisa();
    return outcome === 'accepted';
  };
  return { installata: giaInstallata(), immediata: !!eventoInstallazione, installa };
};
