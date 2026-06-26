import { useState, useRef } from 'react';
import { useNavigate } from 'react-router-dom';
import { useSidebar } from '../../contexts/SidebarContext';
import { useAuth } from '../../contexts/AuthContext';
import {
  MenuIcon,
  SearchIcon,
  UserCircleIcon,
} from 'lucide-react';

const AppHeader = () => {
  const { toggleMobileSidebar, toggleSidebar } = useSidebar();
  // const { toggleTheme } = useTheme();
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const [showUserDropdown, setShowUserDropdown] = useState(false);
  const userDropdownRef = useRef(null);

  // Handle logout
  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  return (
    <header className="sticky top-0 flex w-full bg-white border-green-200 z-40 dark:border-blue-400 dark:bg-gray-900 lg:border-b">
      <div className="flex flex-col items-center justify-between grow lg:flex-row lg:px-6">
        <div className="flex items-center justify-between w-full gap-2 px-3 py-3 border-b border-green-200 dark:border-blue-400 sm:gap-4 lg:justify-normal lg:border-b-0 lg:px-0 lg:py-4">
          <button
            className="items-center justify-center w-10 h-10 text-gray-500 border-green-200 rounded-lg z-40 dark:border-blue-400 lg:flex dark:text-blue-400 lg:h-11 lg:w-11 lg:border"
            onClick={() => {
              if (window.innerWidth >= 1024) {
                toggleSidebar();
              } else {
                toggleMobileSidebar();
              }
            }}
            aria-label="Toggle Sidebar"
          >
            <MenuIcon />
          </button>

          <div className="hidden">
            <form>
              <div className="relative">
                <span className="absolute -translate-y-1/2 pointer-events-none left-4 top-1/2">
                  <SearchIcon className="dark:text-blue-400" />
                </span>
                <input
                  type="text"
                  placeholder="Search or type command..."
                  className="h-11 w-full rounded-lg border border-green-200 bg-transparent py-2.5 pl-12 pr-14 text-sm text-gray-800 shadow-theme-xs placeholder:text-gray-400 focus:border-brand-300 focus:outline-hidden focus:ring-3 focus:ring-green-500/10 dark:border-blue-400 dark:bg-gray-900 dark:text-white/90 dark:placeholder:text-white/30 dark:focus:border-brand-800 xl:w-[430px]"
                />

              </div>
            </form>
          </div>
        </div>

        <div className="flex items-center justify-between w-full gap-4 px-5 py-4 lg:flex shadow-theme-md lg:justify-end lg:px-0 lg:shadow-none">


          {/* <div className="flex items-center gap-2 2xsm:gap-3">
           
            <button
              onClick={toggleTheme}
              className="relative flex items-center justify-center text-gray-500 transition-colors bg-white border border-green-200 rounded-full hover:text-gray-700 h-11 w-11 hover:bg-green-50 dark:border-blue-400 dark:bg-gray-900 dark:text-blue-400 dark:hover:bg-white/[0.05] dark:hover:text-white"
            >
              <SunIcon className="hidden dark:block w-5 h-5" />
              <MoonIcon className="block dark:hidden w-5 h-5" />
            </button>
          </div> */}


          {/* User menu */}
          <div ref={userDropdownRef} className="relative">
            <button
              onClick={() => setShowUserDropdown(!showUserDropdown)}
              className="h-10 w-10 rounded-lg text-sm font-medium shadow-theme-xs bg-white dark:bg-gray-900 border border-green-200 dark:border-blue-400 text-gray-700 dark:text-gray-300 hover:bg-green-50 dark:hover:bg-white/[0.05] focus:border-green-300 focus:outline-none focus:ring-2 focus:ring-green-200 transition-colors duration-200 cursor-pointer flex items-center justify-center"
            >
              <UserCircleIcon className="w-5 h-5 text-green-400" />
            </button>

            {/* User Dropdown - Compact mobile design */}
            {showUserDropdown && user && (
              <div className="absolute top-full right-0 mt-2 w-48 bg-white dark:bg-gray-900 border border-green-200 dark:border-blue-400 rounded-lg shadow-lg z-50 overflow-hidden">
                <div className="px-3 py-2 border-b border-green-200 dark:border-blue-400">
                  <p className="text-xs font-medium text-gray-900 dark:text-white truncate">{user.user_name}</p>
                </div>
                <div>
                  <button
                    onClick={() => { setShowUserDropdown(false); navigate('/profile'); }}
                    className="block w-full text-left px-3 py-1.5 text-xs text-gray-700 dark:text-gray-300 hover:bg-green-50 dark:hover:bg-green-800 transition-colors"
                  >
                    Profile
                  </button>

                  <button
                    onClick={handleLogout}
                    className="block w-full text-left px-3 py-1.5 text-xs text-gray-700 dark:text-gray-300 hover:bg-red-50 dark:hover:bg-red-800 hover:text-red-600 dark:hover:text-red-400 transition-colors"
                  >
                    Sign out
                  </button>
                </div>
              </div>
            )}
          </div>
        </div>
      </div>
    </header>
  );
};

export default AppHeader;
