/** Loading skeletons shared by every page (no layout shift, aria-busy). */
import { Labels } from "../constants";

export function SkeletonCards({ count = 4 }: { count?: number }) {
  return (
    <div className="stat-grid" role="status" aria-label={Labels.loading} aria-busy="true">
      {Array.from({ length: count }, (_, index) => (
        <div key={index} className="skeleton" aria-hidden="true" />
      ))}
    </div>
  );
}

export function SkeletonList({ count = 3 }: { count?: number }) {
  return (
    <div className="card-list" role="status" aria-label={Labels.loading} aria-busy="true">
      {Array.from({ length: count }, (_, index) => (
        <div key={index} className="skeleton skeleton-row" aria-hidden="true" />
      ))}
    </div>
  );
}

export function SkeletonPanel() {
  return (
    <div role="status" aria-label={Labels.loading} aria-busy="true">
      <div className="skeleton skeleton-panel" aria-hidden="true" />
    </div>
  );
}
