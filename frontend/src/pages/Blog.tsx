import { ArrowLeft } from "lucide-react";
import { useState } from "react";
import { Link, useParams } from "react-router";
import { LaunchLink } from "../components/home/Plans";
import { Ace } from "../components/Ace";
import { LogoMark } from "../components/Logo";
import { SiteFooter } from "../components/SiteFooter";
import { SiteNav } from "../components/SiteNav";
import { Eyebrow } from "../components/ui";
import { blogCategories, categoryLabel, findPost, posts, type BlogPost } from "../content/blog";
import { paths } from "../routes";
import { SkipLink } from "./Home";
import NotFound from "./NotFound";

/** Striped stand-in until real images exist. */
function ImagePlaceholder({ label, className = "", tone = "blue" }: { label: string; className?: string; tone?: "blue" | "gray" }) {
  const bg = tone === "blue"
    ? "bg-[repeating-linear-gradient(135deg,#eef4ff_0_10px,#e3ecfd_10px_20px)]"
    : "bg-[repeating-linear-gradient(135deg,#f8fafc_0_10px,#eef2f7_10px_20px)]";
  return (
    <div className={`flex items-end ${bg} ${className}`} aria-hidden="true">
      <span className={`font-mono text-[11px] ${tone === "blue" ? "text-slate" : "text-slate-400"}`}>{label}</span>
    </div>
  );
}

const catClass = "text-xs font-bold tracking-[0.06em] text-blue-deep";

function PostCard({ post }: { post: BlogPost }) {
  return (
    <Link to={paths.blogPost(post.slug)} className="flex flex-col overflow-hidden rounded-[20px] border border-line text-navy transition hover:border-blue-300">
      <ImagePlaceholder label="post image" tone="gray" className="aspect-[16/10] p-3" />
      <div className="flex flex-1 flex-col gap-2.5 p-5">
        <span className={catClass}>{post.cat}</span>
        <h3 className="text-[21px] font-bold leading-tight">{post.title}</h3>
        <p className="text-sm leading-relaxed text-slate">{post.excerpt}</p>
        <span className="mt-auto pt-1.5 text-[13px] text-slate-400">{post.date} · {post.read}</span>
      </div>
    </Link>
  );
}

function BlogIndex() {
  const [cat, setCat] = useState<string>("All");
  const all = cat === "All";
  const list = posts.filter((p) => all || p.cat === cat);
  const [featured] = posts;
  return (
    <>
      <section className="mx-auto flex max-w-[1200px] flex-wrap items-end justify-between gap-6 px-6 pb-6 pt-14">
        <div className="flex max-w-[640px] flex-col gap-3">
          <Eyebrow>The Aptora blog</Eyebrow>
          <h1 className="text-[clamp(38px,5vw,60px)] font-extrabold leading-[1.03] tracking-[-0.03em]">Study smarter for the SAT and ACT.</h1>
          <p className="text-lg leading-relaxed text-slate">Strategy, test-day advice and notes from the team building Aptora.</p>
        </div>
        <Ace mood="curious" intro="glance" name="blog" className="size-[120px] shrink-0" />
      </section>

      <section className="mx-auto max-w-[1200px] px-6 pb-6">
        <div role="group" aria-label="Filter posts by category" className="flex flex-wrap gap-2">
          {blogCategories.map((c) => (
            <button
              key={c}
              type="button"
              aria-pressed={cat === c}
              onClick={() => setCat(c)}
              className={`min-h-[38px] cursor-pointer rounded-full border px-4 text-sm font-semibold transition ${
                cat === c ? "border-navy bg-navy text-white" : "border-line bg-white text-slate-600 hover:border-slate-300"
              }`}
            >
              {categoryLabel(c)}
            </button>
          ))}
        </div>
      </section>

      {all && (
        <section className="mx-auto max-w-[1200px] px-6 pb-10 pt-2">
          <Link
            to={paths.blogPost(featured.slug)}
            className="flex flex-wrap overflow-hidden rounded-3xl border border-line text-navy shadow-[0_18px_40px_-26px_rgba(37,99,235,0.35)] transition hover:border-blue-300"
          >
            <ImagePlaceholder label="featured image · 1200×800" className="min-h-[280px] flex-[1_1_420px] p-4" />
            <div className="flex flex-[1_1_380px] flex-col justify-center gap-3.5 p-[clamp(24px,3vw,40px)]">
              <span className={catClass}>FEATURED · {featured.cat}</span>
              <h2 className="text-[clamp(26px,3vw,36px)] font-extrabold leading-[1.1] tracking-[-0.02em]">{featured.title}</h2>
              <p className="leading-relaxed text-slate">{featured.excerpt}</p>
              <span className="text-[13px] text-slate">{featured.author} · {featured.date} · {featured.read}</span>
            </div>
          </Link>
        </section>
      )}

      <section className="mx-auto max-w-[1200px] px-6 pb-24">
        <div className="grid grid-cols-[repeat(auto-fill,minmax(min(100%,320px),1fr))] gap-5">
          {(all ? list.slice(1) : list).map((p) => <PostCard key={p.slug} post={p} />)}
        </div>
      </section>
    </>
  );
}

function BlogArticle({ post }: { post: BlogPost }) {
  const more = posts.filter((p) => p.slug !== post.slug).slice(0, 3);
  return (
    <>
      <article className="mx-auto flex max-w-[720px] flex-col gap-5 px-6 pb-[72px] pt-12">
        <Link to={paths.blog} className="flex items-center gap-1.5 self-start text-sm font-semibold text-blue-deep">
          <ArrowLeft className="size-4" aria-hidden="true" />
          All posts
        </Link>
        <span className={catClass}>{post.cat}</span>
        <h1 className="text-[clamp(34px,4.6vw,52px)] font-extrabold leading-[1.06] tracking-[-0.03em]">{post.title}</h1>
        <p className="text-[19px] leading-relaxed text-slate-600">{post.excerpt}</p>
        <div className="flex items-center gap-3 border-y border-line py-3.5">
          <span className="grid size-10 shrink-0 place-items-center rounded-full bg-[#eef4ff]">
            <LogoMark className="h-5 w-auto text-blue" />
          </span>
          <span className="flex flex-col">
            <span className="text-sm font-semibold">{post.author}</span>
            <span className="text-[13px] text-slate">{post.date} · {post.read}</span>
          </span>
        </div>
        <ImagePlaceholder label="article image · 1600×900" className="aspect-video rounded-[18px] p-3.5" />
        {post.body.map((b, i) =>
          "h" in b ? (
            <h2 key={i} className="mt-3 text-[26px] font-extrabold tracking-[-0.01em]">{b.h}</h2>
          ) : (
            <p key={i} className="text-lg leading-[1.75] text-slate-700">{b.p}</p>
          ),
        )}
        <div className="mt-6 flex flex-wrap items-center gap-4 rounded-[20px] bg-sky p-[22px]">
          <Ace mood="happy" onView="wave" name="blogcta" className="size-[72px] shrink-0" />
          <div className="flex flex-[1_1_260px] flex-col gap-1">
            <span className="font-display text-xl font-extrabold">Find out where you stand</span>
            <span className="text-sm text-slate">Take a free 30-minute ACT or 36-minute SAT diagnostic and get a daily plan for what to study next.</span>
          </div>
          <LaunchLink to={paths.signup} className="btn btn-primary font-bold" waitlistLabel="Join the waitlist">Start free</LaunchLink>
        </div>
      </article>
      <section className="mx-auto flex max-w-[1200px] flex-col gap-5 px-6 pb-24">
        <h2 className="text-2xl font-extrabold">Keep reading</h2>
        <div className="grid grid-cols-[repeat(auto-fill,minmax(min(100%,320px),1fr))] gap-5">
          {more.map((p) => (
            <Link key={p.slug} to={paths.blogPost(p.slug)} className="flex flex-col gap-2 rounded-[20px] border border-line p-5 text-navy transition hover:border-blue-300">
              <span className={catClass}>{p.cat}</span>
              <h3 className="text-[19px] font-bold leading-tight">{p.title}</h3>
              <span className="text-[13px] text-slate-400">{p.read}</span>
            </Link>
          ))}
        </div>
      </section>
    </>
  );
}

export default function Blog() {
  const { slug } = useParams();
  const post = slug ? findPost(slug) : undefined;
  if (slug && !post) return <NotFound />;
  return (
    <>
      <SkipLink />
      <SiteNav />
      <main id="main">{post ? <BlogArticle key={post.slug} post={post} /> : <BlogIndex />}</main>
      <SiteFooter />
    </>
  );
}
