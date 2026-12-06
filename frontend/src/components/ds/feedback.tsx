import { CircleAlert, CircleCheck, Lock, WifiOff, X } from "lucide-react";
import { createContext, useCallback, useContext, useEffect, useRef, useState, useSyncExternalStore, type ReactNode } from "react";
import { Link } from "react-router";
import { Ace, type AceAction, type AceMood } from "../Ace";

/** Friendly empty state with Ace. */
export function EmptyState({ title, body, action, mood = "curious" }: { title: string; body?: string; action?: ReactNode; mood?: AceMood }) {
  return (
    <div className="flex flex-col items-center gap-2 rounded-[14px] border border-dashed border-slate-300 px-4 py-7 text-center">
      <Ace mood={mood} className="size-14 shrink-0" interactive={false} />
      <p className="font-display text-[17px] font-bold">{title}</p>
      {body && <p className="text-[13px] text-slate">{body}</p>}
      {action && <div className="text-[13px] font-semibold">{action}</div>}
    </div>
  );
}

/** Grey placeholder block while data loads. */
export function Skeleton({ className = "" }: { className?: string }) {
  return <span aria-hidden="true" className={`block animate-pulse rounded-[5px] bg-[#eef2f7] ${className}`} />;
}

/** The standard card skeleton from the design. */
export function CardSkeleton() {
  return (
    <div className="flex flex-col gap-2.5 rounded-[14px] border border-slate-100 p-4" role="status" aria-label="Loading">
      <div className="flex items-center gap-2.5">
        <Skeleton className="size-10 rounded-xl" />
        <span className="flex flex-1 flex-col gap-1.5"><Skeleton className="h-2.5 w-2/5" /><Skeleton className="h-3.5 w-[70%] bg-line" /></span>
      </div>
      <Skeleton className="h-2" />
      <div className="grid grid-cols-3 gap-2"><Skeleton className="h-[34px] rounded-lg" /><Skeleton className="h-[34px] rounded-lg" /><Skeleton className="h-[34px] rounded-lg" /></div>
    </div>
  );
}

export function ErrorState({ title, body = "Something went wrong on our side. Your answers are saved.", onRetry }: { title: string; body?: string; onRetry?: () => void }) {
  return (
    <div role="alert" className="flex flex-col gap-2 rounded-[14px] border border-red-200 bg-red-50 p-5">
      <span className="flex items-center gap-2 font-bold text-red-700"><CircleAlert className="size-[18px]" aria-hidden="true" />{title}</span>
      <p className="text-[13px] text-red-900">{body}</p>
      {onRetry && (
        <button type="button" onClick={onRetry} className="cursor-pointer self-start rounded-[9px] border border-red-200 bg-white px-3 py-[7px] text-[13px] font-semibold text-red-700 hover:bg-red-50">
          Try again
        </button>
      )}
    </div>
  );
}

const onlineStore = {
  subscribe: (cb: () => void) => {
    window.addEventListener("online", cb);
    window.addEventListener("offline", cb);
    return () => { window.removeEventListener("online", cb); window.removeEventListener("offline", cb); };
  },
  get: () => navigator.onLine,
  server: () => true,
};
export const useOnline = () => useSyncExternalStore(onlineStore.subscribe, onlineStore.get, onlineStore.server);

/** Top banner shown only while the browser is offline. */
export function OfflineBanner() {
  const online = useOnline();
  if (online) return null;
  return (
    <div role="status" className="flex items-center gap-2.5 bg-navy px-3.5 py-3 text-sm text-white">
      <WifiOff className="size-[18px] shrink-0" aria-hidden="true" />
      <span className="flex-1">You're offline. Answers will sync when you reconnect.</span>
    </div>
  );
}

/** Content that unlocks once prerequisites reach Familiar. */
export function LockedCard({ title, prereqs, action }: { title: string; prereqs: { name: string; status: string; done?: boolean }[]; action?: { label: string; to: string } }) {
  return (
    <div className="flex flex-col gap-2.5 rounded-[14px] border border-line bg-slate-50 p-[18px]">
      <span className="flex items-center gap-2.5">
        <span className="grid size-9 place-items-center rounded-[10px] bg-line text-slate"><Lock className="size-[18px]" aria-hidden="true" /></span>
        <span className="font-bold">{title}</span>
        <span className="sr-only">(locked)</span>
      </span>
      <p className="text-[13px] leading-normal text-slate-600">Unlocks when these reach Familiar:</p>
      {prereqs.map((p) => (
        <span key={p.name} className="flex justify-between text-[13px]">
          {p.name}
          <strong className={p.done ? "text-green-600" : "text-blue-deep"}>{p.status}</strong>
        </span>
      ))}
      {action && <Link to={action.to} className="text-[13px] font-semibold text-blue-deep">{action.label}</Link>}
    </div>
  );
}

/** Blue upgrade card shown when a free limit is reached. */
export function UpgradePrompt({ title, body, cta, to, note }: { title: string; body: string; cta: string; to: string; note?: string }) {
  return (
    <div className="flex flex-col gap-2.5 rounded-[14px] bg-blue-deep bg-[radial-gradient(rgba(255,255,255,0.14)_1.5px,transparent_1.5px)] bg-size-[20px_20px] p-[18px] text-white">
      <span className="font-display text-lg font-bold">{title}</span>
      <span className="text-[13px] text-blue-100">{body}</span>
      <div className="flex items-center gap-2">
        <Link to={to} className="rounded-[10px] bg-white px-3 py-2 text-[13px] font-bold text-navy hover:bg-sky">{cta}</Link>
        {note && <span className="px-1 py-2 text-[13px] text-blue-100">{note}</span>}
      </div>
    </div>
  );
}

/** Ace with a speech bubble. */
export function AceBubble({ children, mood = "idle", intro }: { children: ReactNode; mood?: AceMood; intro?: AceAction }) {
  return (
    <div className="flex items-end gap-3">
      <Ace mood={mood} intro={intro} className="size-[54px] shrink-0" />
      <span className="rounded-[14px_14px_14px_4px] border border-line bg-white px-3 py-2.5 text-[13px]">{children}</span>
    </div>
  );
}

/**
 * Modal confirmation dialog on the native <dialog> element (focus trap, Esc to close, inert background).
 * Render it conditionally or keep it mounted and toggle `open`.
 */
export function Dialog({ open, title, children, onClose, actions }: { open: boolean; title: string; children?: ReactNode; onClose: () => void; actions: ReactNode }) {
  const ref = useRef<HTMLDialogElement>(null);
  useEffect(() => {
    const d = ref.current;
    if (!d) return;
    if (open && !d.open) d.showModal();
    if (!open && d.open) d.close();
  }, [open]);
  return (
    <dialog
      ref={ref}
      onClose={onClose}
      // Escape fires `cancel` right away, but Chrome can deliver the matching `close` late. Until it
      // arrives the parent still thinks the dialog is open, and the next click to reopen it does nothing.
      onCancel={onClose}
      onClick={(e) => e.target === ref.current && onClose()}
      aria-labelledby="dialog-title"
      className="m-auto w-[min(92vw,440px)] rounded-2xl border border-line p-0 text-navy shadow-[0_20px_40px_-20px_rgba(16,28,56,0.4)] backdrop:bg-navy/40"
    >
      <div className="flex flex-col gap-2.5 p-5">
        <h2 id="dialog-title" className="text-[19px] font-extrabold">{title}</h2>
        {children && <div className="text-sm leading-normal text-slate-600">{children}</div>}
        <div className="mt-1 flex justify-end gap-2">{actions}</div>
      </div>
    </dialog>
  );
}

// ---------- Toasts ----------

type Toast = { id: number; text: ReactNode; tone: "dark" | "ace"; action?: { label: string; to: string } };
type ToastApi = { show: (t: Omit<Toast, "id"> & { ms?: number }) => void };
const ToastContext = createContext<ToastApi>({ show: () => {} });
export const useToast = () => useContext(ToastContext);

/** Wrap the app once; then `useToast().show({ text: "Changes saved", tone: "dark" })`. */
export function ToastProvider({ children }: { children: ReactNode }) {
  const [toasts, setToasts] = useState<Toast[]>([]);
  const seq = useRef(0);
  const dismiss = useCallback((id: number) => setToasts((ts) => ts.filter((t) => t.id !== id)), []);
  const show = useCallback<ToastApi["show"]>(({ ms = 4000, ...t }) => {
    const id = ++seq.current;
    setToasts((ts) => [...ts.slice(-2), { ...t, id }]);
    setTimeout(() => dismiss(id), ms);
  }, [dismiss]);
  return (
    <ToastContext.Provider value={{ show }}>
      {children}
      <div aria-live="polite" className="pointer-events-none fixed inset-x-0 bottom-[80px] z-50 flex flex-col items-center gap-2 px-4 min-[900px]:bottom-6">
        {toasts.map((t) => <ToastView key={t.id} toast={t} onClose={() => dismiss(t.id)} />)}
      </div>
    </ToastContext.Provider>
  );
}

export function ToastView({ toast, onClose }: { toast: Omit<Toast, "id">; onClose?: () => void }) {
  if (toast.tone === "ace") {
    return (
      <div className="pop pointer-events-auto flex w-full max-w-[420px] items-center gap-3 rounded-xl border border-line bg-white px-3.5 py-3 text-sm shadow-[0_12px_24px_-14px_rgba(16,28,56,0.35)]">
        <Ace mood="proud" intro="hop" track={false} interactive={false} className="size-[34px] shrink-0" />
        <span className="flex-1">{toast.text}</span>
        {toast.action && <Link to={toast.action.to} className="text-[13px] font-semibold text-blue-deep">{toast.action.label}</Link>}
        {onClose && <button type="button" onClick={onClose} aria-label="Dismiss" className="cursor-pointer text-slate hover:text-navy"><X className="size-4" /></button>}
      </div>
    );
  }
  return (
    <div className="pop pointer-events-auto flex w-full max-w-[420px] items-center gap-2.5 rounded-xl bg-navy px-3.5 py-3 text-sm text-white">
      <CircleCheck className="size-[18px] shrink-0 text-green-400" aria-hidden="true" />
      <span className="flex-1">{toast.text}</span>
      {onClose && <button type="button" onClick={onClose} aria-label="Dismiss" className="cursor-pointer text-slate-300 hover:text-white"><X className="size-4" /></button>}
    </div>
  );
}
