import React from 'react';
import { Menu, Bell, Search, Sun, Moon } from 'lucide-react';
import { cn } from '../../lib/utils';

interface TopBarProps {
    onMenuClick: () => void;
}

export function TopBar({ onMenuClick }: TopBarProps) {
    return (
        <header className="h-16 border-b bg-card/50 backdrop-blur-sm sticky top-0 z-30 px-6 flex items-center justify-between gap-4">
            <div className="flex items-center gap-4">
                <button
                    onClick={onMenuClick}
                    className="lg:hidden p-2 hover:bg-accent rounded-md"
                >
                    <Menu className="h-5 w-5" />
                </button>

                <div className="hidden md:flex items-center gap-2 text-muted-foreground bg-accent/50 px-3 py-1.5 rounded-md w-64">
                    <Search className="h-4 w-4" />
                    <input
                        type="text"
                        placeholder="Search..."
                        className="bg-transparent border-none outline-none text-sm w-full placeholder:text-muted-foreground"
                    />
                </div>
            </div>

            <div className="flex items-center gap-2">
                <button className="p-2 hover:bg-accent rounded-full text-muted-foreground">
                    <Bell className="h-5 w-5" />
                </button>
                <button className="p-2 hover:bg-accent rounded-full text-muted-foreground">
                    <Sun className="h-5 w-5" />
                </button>
            </div>
        </header>
    );
}
