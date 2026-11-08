import React, { useState } from 'react';
import { Download, Share, PlusSquare, MoreVertical } from 'lucide-react';
import { Dialog, DialogContent, DialogHeader, DialogTitle } from './ui/dialog';
import { isIOS, useInstallaApp } from '../lib/installaApp';

const Passo = ({ n, icona: Icona, children }) => (
  <li className="flex gap-3 items-start">
    <span className="w-6 h-6 shrink-0 rounded-full bg-[#1E4D8C] text-white text-xs font-bold flex items-center justify-center">{n}</span>
    <span className="text-sm text-gray-800 leading-relaxed">{children}{Icona && <Icona size={15} className="inline ml-1 -mt-0.5 text-[#1E4D8C]" />}</span>
  </li>
);

const Istruzioni = () => (isIOS() ? (
  <ol className="space-y-3" data-testid="installa-istruzioni-ios">
    <Passo n={1}>Apri il portale con <b>Safari</b></Passo>
    <Passo n={2} icona={Share}>Tocca il pulsante <b>Condividi</b></Passo>
    <Passo n={3} icona={PlusSquare}>Scegli <b>Aggiungi alla schermata Home</b> e poi <b>Aggiungi</b></Passo>
  </ol>
) : (
  <ol className="space-y-3" data-testid="installa-istruzioni-altro">
    <Passo n={1}>Apri il portale con <b>Chrome</b>, <b>Edge</b> o <b>Samsung Internet</b></Passo>
    <Passo n={2} icona={MoreVertical}>Apri il menu del browser (i tre puntini)</Passo>
    <Passo n={3}>Scegli <b>Installa app</b> oppure <b>Aggiungi a schermata Home</b></Passo>
  </ol>
));

export const InstallaAppButton = ({ variante = 'login' }) => {
  const { installata, immediata, installa } = useInstallaApp();
  const [aperto, setAperto] = useState(false);
  if (installata) return null;

  const clic = async () => { if (!(immediata && await installa())) setAperto(!immediata); };
  const stile = variante === 'login'
    ? 'w-full justify-center border border-[#1E4D8C] text-[#1E4D8C] hover:bg-blue-50 py-2.5 rounded-md text-sm font-medium'
    : 'w-full justify-center bg-blue-50 text-[#1E4D8C] hover:bg-blue-100 py-2 rounded-md text-sm font-medium';

  return (
    <>
      <button type="button" onClick={clic} className={`inline-flex items-center gap-2 transition-colors ${stile}`} data-testid={`installa-app-btn-${variante}`}>
        <Download size={16} /> Installa l'app
      </button>
      <Dialog open={aperto} onOpenChange={setAperto}>
        <DialogContent className="max-w-sm" data-testid="installa-app-dialog">
          <DialogHeader><DialogTitle>Installa il portale sul telefono</DialogTitle></DialogHeader>
          <p className="text-sm text-gray-600">Avrai l'icona SLA sulla schermata Home, come una normale app, e potrai ricevere le notifiche.</p>
          <Istruzioni />
        </DialogContent>
      </Dialog>
    </>
  );
};
