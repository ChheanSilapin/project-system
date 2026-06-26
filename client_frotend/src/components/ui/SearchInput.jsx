import { useEffect, useState } from 'react';
import { SearchIcon, XMarkIcon } from '../../icons';

const SearchInput = ({
  defaultValue = '',
  placeholder = 'Search... (press Enter or pause to apply)',
  delay = 400,
  onDebouncedChange,
  className = '',
}) => {
  const [value, setValue] = useState(defaultValue);

  useEffect(() => {
    const t = setTimeout(() => {
      if (typeof onDebouncedChange === 'function') {
        onDebouncedChange(value.trim());
      }
    }, delay);
    return () => clearTimeout(t);
  }, [value, delay, onDebouncedChange]);

  return (
    <div className={`relative ${className}`}>
      <span className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-500 dark:text-gray-400">
        <SearchIcon className="w-4 h-4" />
      </span>
      <input
        type="text"
        value={value}
        onChange={(e) => setValue(e.target.value)}
        placeholder={placeholder}
        className="h-9 w-full rounded-lg border border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-800 text-sm pl-9 pr-8 text-gray-800 dark:text-white/90 placeholder:text-gray-400 focus:outline-none focus:ring-2 focus:ring-blue-500/20 dark:focus:border-blue-400"
      />
      {value && (
        <button
          type="button"
          aria-label="Clear search"
          onClick={() => setValue('')}
          className="absolute right-2 top-1/2 -translate-y-1/2 text-gray-500 hover:text-gray-700 dark:text-gray-400 dark:hover:text-gray-300"
        >
          <XMarkIcon className="w-4 h-4" />
        </button>
      )}
    </div>
  );
};

export default SearchInput;

