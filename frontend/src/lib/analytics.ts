/**
 * Single place to plug in an analytics provider. Nothing is sent anywhere yet.
 * To connect one, call setAnalyticsProvider() in main.tsx. Never pass names or emails.
 */
export type AnalyticsEvent =
  | "page_view"
  | "waitlist_cta_click"
  | "waitlist_form_start"
  | "waitlist_signup_success"
  | "diagnostic_start"
  | "diagnostic_complete"
  | "actillion_waitlist_modal";

type Props = Record<string, string>;
type Provider = (event: AnalyticsEvent, props: Props) => void;

let provider: Provider = () => {};
export const setAnalyticsProvider = (next: Provider) => {
  provider = next;
};
export const track = (event: AnalyticsEvent, props: Props = {}) => provider(event, props);
