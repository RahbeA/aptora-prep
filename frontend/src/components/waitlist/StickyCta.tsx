import { useEffect, useState } from "react";
import { useJoined } from "../../lib/hooks";
import { WaitlistLink } from "../ui";

/** Phone-only bottom button. Hidden whenever a signup form is already on screen. */
export function StickyCta() {
  const [show, setShow] = useState(false);
  const joined = useJoined();
  useEffect(() => {
    const check = () => {
      const formVisible = [...document.querySelectorAll("form[aria-label], .success")].some((f) => {
        const r = f.getBoundingClientRect();
        return r.bottom > 0 && r.top < window.innerHeight;
      });
      setShow(window.scrollY > 200 && !formVisible);
    };
    window.addEventListener("scroll", check, { passive: true });
    check();
    return () => window.removeEventListener("scroll", check);
  }, []);
  if (!show || joined) return null;
  return (
    <div className="fixed inset-x-0 bottom-0 z-30 border-t border-line bg-white/90 px-4 pt-3 backdrop-blur pb-[max(0.75rem,env(safe-area-inset-bottom))] md:hidden">
      <WaitlistLink location="sticky_mobile" className="w-full">Join the Waitlist</WaitlistLink>
    </div>
  );
}
