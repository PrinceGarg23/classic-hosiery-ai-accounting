/** Global search (Ctrl/Cmd+K): parties, products, invoices, expenses. */
import { useEffect, useRef, useState } from "react";
import { globalSearch } from "../api/client";
import type { GlobalSearchResult, SearchHit } from "../api/types";
import { SearchLabels } from "../constants";
import type { AppView } from "./AppNav";

const KIND_VIEW: Record<string, AppView> = {
  party: "parties",
  item: "items",
  entry: "bills",
  expense: "accounts",
};

export function GlobalSearch({ onNavigate }: { onNavigate: (view: AppView) => void }) {
  const [query, setQuery] = useState("");
  const [result, setResult] = useState<GlobalSearchResult | null>(null);
  const [open, setOpen] = useState(false);
  const inputRef = useRef<HTMLInputElement>(null);

  useEffect(() => {
    function onKey(event: KeyboardEvent) {
      if ((event.ctrlKey || event.metaKey) && event.key.toLowerCase() === "k") {
        event.preventDefault();
        inputRef.current?.focus();
        inputRef.current?.select();
      }
      if (event.key === "Escape") setOpen(false);
    }
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, []);

  useEffect(() => {
    if (query.trim().length < 2) {
      setResult(null);
      return;
    }
    const timer = window.setTimeout(() => {
      globalSearch(query)
        .then((data) => {
          setResult(data);
          setOpen(true);
        })
        .catch(() => setResult(null));
    }, 250);
    return () => window.clearTimeout(timer);
  }, [query]);

  const groups: { label: string; hits: SearchHit[] }[] = result
    ? [
        { label: SearchLabels.parties, hits: result.parties },
        { label: SearchLabels.items, hits: result.items },
        { label: SearchLabels.entries, hits: result.entries },
        { label: SearchLabels.expenses, hits: result.expenses },
      ].filter((group) => group.hits.length > 0)
    : [];

  return (
    <div className="global-search">
      <input
        ref={inputRef}
        type="search"
        value={query}
        placeholder={`${SearchLabels.placeholder} (${SearchLabels.hint})`}
        aria-label={SearchLabels.placeholder}
        onChange={(e) => setQuery(e.target.value)}
        onFocus={() => result && setOpen(true)}
        onBlur={() => window.setTimeout(() => setOpen(false), 200)}
      />
      {open && query.trim().length >= 2 && (
        <div className="search-results" role="listbox" aria-label={SearchLabels.placeholder}>
          {groups.length === 0 && <p className="search-empty">{SearchLabels.noResults}</p>}
          {groups.map((group) => (
            <div key={group.label}>
              <p className="search-group">{group.label}</p>
              {group.hits.map((hit) => (
                <button
                  key={`${hit.kind}-${hit.id}`}
                  type="button"
                  className="search-hit"
                  onClick={() => {
                    onNavigate(KIND_VIEW[hit.kind] ?? "home");
                    setOpen(false);
                    setQuery("");
                  }}
                >
                  <strong>{hit.title}</strong>
                  <span>{hit.subtitle}</span>
                </button>
              ))}
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
