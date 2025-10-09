import { SidebarTrigger } from "@/components/ui/sidebar";
import UserMenu from "@/components/user/UserMenu";

const Header = () => {
    return (
        <header
            className="sticky top-0 z-50 flex h-16 shrink-0 items-center justify-between px-4 
                 bg-white dark:bg-gray-900 
                 shadow-sm dark:shadow-gray-800 
                 transition-[width,height,background-color] ease-linear 
                 group-has-data-[collapsible=icon]/sidebar-wrapper:h-12"
        >
            <div className="flex items-center gap-2">
                <SidebarTrigger className="-ml-1" />
            </div>

            <div className="flex items-center gap-4">
                <UserMenu />
            </div>
        </header>
    );
};

export default Header;
