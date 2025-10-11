"use client";

import { Card, CardContent } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";

const CourseCardSkeleton = () => {
    return (
        <Card className="p-4 rounded-2xl shadow-sm border w-full max-w-sm">
            <div className="flex items-start justify-between">
                <Skeleton className="w-8 h-8 rounded-full" />

                <Skeleton className="w-5 h-5 rounded-full" />
            </div>

            <CardContent className="p-0 mt-1 space-y-2">
                <Skeleton className="h-5 w-3/4 rounded-md" />

                <Skeleton className="h-4 w-full rounded-md" />
                <Skeleton className="h-4 w-5/6 rounded-md" />

                <div className="flex items-center gap-4 mt-2">
                    <div className="flex items-center gap-1">
                        <Skeleton className="w-4 h-4 rounded-md" />
                        <Skeleton className="h-3 w-16 rounded-md" />
                    </div>
                    <div className="flex items-center gap-1">
                        <Skeleton className="w-4 h-4 rounded-md" />
                        <Skeleton className="h-3 w-8 rounded-md" />
                    </div>
                </div>
            </CardContent>
        </Card>
    );
};

export default CourseCardSkeleton;
