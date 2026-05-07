"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { Target, LayoutDashboard, Sparkles, Search, Heart, Clock, Settings } from "lucide-react";

export function Navbar() {
  const pathname = usePathname();

  const navItems = [
    { name: "Özet", href: "/", icon: LayoutDashboard },
    { name: "Cilt Analizi", href: "/analysis", icon: Sparkles },
    { name: "Favorilerim", href: "/favorites", icon: Heart },
    { name: "Geçmiş", href: "/history", icon: Clock },
  ];

  return (
    <header className="w-full bg-brand-deep/80 backdrop-blur-xl border-b border-brand-purple/20 flex items-center justify-between px-6 py-4 flex-shrink-0 z-20">
      <div className="flex items-center gap-3 cursor-pointer">
        <Target className="w-8 h-8 text-brand-purple" />
        <h1 className="text-2xl font-bold tracking-tight text-brand-light">
          Aura<span className="text-brand-purple">Mate</span>
        </h1>
      </div>

      <nav className="flex items-center gap-2">
        {navItems.map((item) => {
          const isActive = pathname === item.href;
          const Icon = item.icon;
          return (
            <Link
              key={item.name}
              href={item.href}
              className={`flex items-center gap-2 px-4 py-2 rounded-xl transition-all duration-200 ${
                isActive
                  ? "bg-brand-purple/20 text-brand-purple border border-brand-purple/30 font-semibold shadow-[0_0_15px_rgba(138,126,196,0.2)]"
                  : "text-brand-light/70 hover:bg-brand-purple/10 hover:text-brand-light"
              }`}
            >
              <Icon className={`w-4 h-4 ${isActive ? "text-brand-purple" : "text-brand-light/50"}`} />
              <span className="text-sm">{item.name}</span>
            </Link>
          );
        })}
      </nav>
    </header>
  );
}
