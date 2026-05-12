"use client";

import { useState } from 'react';
import Link from "next/link";
import { SearchIcon } from 'lucide-react';

import { Button } from '@/components/ui/button';

import {
  Command,
  CommandDialog,
  CommandEmpty,
  CommandGroup,
  CommandInput,
  CommandItem,
  CommandList,
} from "@/components/ui/command"

type NavigationItem = {
  title: string
  href: string
}[]

interface NavbarProps {
  loading?: boolean;
  setLoading?: (loading: boolean) => void;
  navigationData: NavigationItem;
}

const Navbar = ({ loading = false, navigationData }: NavbarProps) => {
  const [open, setOpen] = useState(false);

  return (
    <header className='bg-background sticky top-0 z-50'>
      <div className='mx-auto flex max-w-7xl items-center justify-between gap-8 px-4 py-7 sm:px-6'>
        <div className='text-muted-foreground flex flex-1 items-center gap-8 font-medium md:justify-center lg:gap-16'>
          {navigationData.slice(0, Math.ceil(navigationData.length / 2)).map(item => (
            <Link
              key={item.title}
              href={item.href}
              aria-disabled={loading}
              tabIndex={loading ? -1 : 0}
              className={
                'hover:text-primary max-md:hidden' +
                (loading ? ' pointer-events-none opacity-50' : '')
              }
              onClick={loading ? (e) => e.preventDefault() : undefined}
            >
              {item.title}
            </Link>
          ))}
          <Link
            href="/"
            aria-disabled={loading}
            tabIndex={loading ? -1 : 0}
            className={
              'title-highlight tracking-wide' +
              (loading ? ' pointer-events-none opacity-50' : '')
            }
            onClick={loading ? (e) => e.preventDefault() : undefined}
          >
            <span className="title-highlight tracking-wide">Audio Mix Analyzer</span>
          </Link>
          {navigationData.slice(Math.ceil(navigationData.length / 2)).map(item => (
            <Link
              key={item.title}
              href={item.href}
              aria-disabled={loading}
              tabIndex={loading ? -1 : 0}
              className={
                'hover:text-primary max-md:hidden' +
                (loading ? ' pointer-events-none opacity-50' : '')
              }
              onClick={loading ? (e) => e.preventDefault() : undefined}
            >
              {item.title}
            </Link>
          ))}
        </div>

        <div className='flex items-center gap-6'>
          <Button
            onClick={() => {
              if (!loading) setOpen(true);
            }}
            variant='ghost' 
            size='icon'
            disabled={loading}
          >
            <SearchIcon />
            <span className='sr-only'>Search</span>
          </Button>
          <CommandDialog open={open && !loading} onOpenChange={(nextOpen) => setOpen(loading ? false : nextOpen)}>
            <Command>
              <CommandInput placeholder="Search..." />
              <CommandList>
                <CommandEmpty>No results found.</CommandEmpty>
                <CommandGroup heading="Navigation">
                  {navigationData?.map((item) => (
                    <CommandItem
                      key={item.title}
                      onSelect={() => {
                        if (!loading) window.location.href = item.href;
                      }}
                      aria-disabled={loading}
                      className={loading ? 'pointer-events-none opacity-50' : undefined}
                    >
                      {item.title}
                    </CommandItem>
                  ))}
                </CommandGroup>
              </CommandList>
            </Command>
          </CommandDialog>
        </div>
      </div>
    </header>
  )
}

export default Navbar
