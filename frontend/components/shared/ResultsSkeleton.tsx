export function ResultsSkeleton() {
  return (
    <div className="w-full space-y-4 animate-fade-in">
      {/* Header skeleton */}
      <div className="glass-card rounded-2xl p-6">
        <div className="flex items-start gap-4">
          {/* Thumbnail skeleton */}
          <div className="skeleton w-28 h-20 rounded-xl flex-shrink-0" />
          <div className="flex-1 space-y-3 min-w-0">
            <div className="skeleton h-5 w-3/4 rounded-lg" />
            <div className="skeleton h-4 w-1/2 rounded-lg" />
            <div className="flex gap-2">
              <div className="skeleton h-6 w-16 rounded-md" />
              <div className="skeleton h-6 w-20 rounded-md" />
            </div>
          </div>
        </div>
      </div>

      {/* Video rows skeleton */}
      {[1, 2, 3, 4].map((i) => (
        <div key={i} className="glass-card rounded-xl p-4">
          <div className="flex items-center gap-4">
            <div className="skeleton h-6 w-16 rounded-md flex-shrink-0" />
            <div className="skeleton h-5 w-20 rounded-md flex-shrink-0" />
            <div className="skeleton h-4 flex-1 rounded-md" />
            <div className="skeleton h-9 w-28 rounded-lg flex-shrink-0" />
          </div>
        </div>
      ))}

      <p className="text-center text-white/30 text-sm animate-pulse-slow">
        Scanning page for video sources…
      </p>
    </div>
  );
}
