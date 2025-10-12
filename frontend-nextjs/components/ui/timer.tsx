import { useState, useEffect, useRef } from 'react';
import { Timer as TimerIcon } from 'lucide-react';
import { cn } from '@/lib/utils';

interface TimerProps {
   isRunning?: boolean;
   initialTime?: number;
   onTimeUpdate?: (seconds: number) => void;
   className?: string;
}

export function Timer({
   isRunning = true,
   initialTime = 0,
   onTimeUpdate,
   className,
}: TimerProps) {
   const [time, setTime] = useState(initialTime);
   const intervalRef = useRef<NodeJS.Timeout | null>(null);
   const startTimeRef = useRef<number>(Date.now() - initialTime * 1000);

   useEffect(() => {
      if (isRunning) {
         intervalRef.current = setInterval(() => {
            const newTime = Math.floor(
               (Date.now() - startTimeRef.current) / 1000
            );
            setTime(newTime);
         }, 1000);
      } else if (intervalRef.current) {
         const newTime = Math.floor((Date.now() - startTimeRef.current) / 1000);
         setTime(newTime);
         onTimeUpdate?.(newTime);
         clearInterval(intervalRef.current);
      }

      return () => {
         if (intervalRef.current) clearInterval(intervalRef.current);
      };
   }, [isRunning, onTimeUpdate]);

   const formatTime = (seconds: number) => {
      const mins = Math.floor(seconds / 60);
      const secs = seconds % 60;
      return `${mins}:${secs.toString().padStart(2, '0')}`;
   };

   return (
      <div
         className={cn('flex items-center gap-2 text-lg font-mono', className)}
      >
         <TimerIcon
            className={cn(
               'h-5 w-5',
               isRunning ? 'text-green-600 animate-pulse' : 'text-gray-400'
            )}
         />
         <span className={cn(isRunning ? 'text-green-600' : 'text-gray-600')}>
            {formatTime(time)}
         </span>
      </div>
   );
}
