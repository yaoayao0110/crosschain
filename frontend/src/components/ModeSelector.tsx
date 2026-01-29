import { Check } from 'lucide-react';
import { useStore } from '../store/useStore';
import clsx from 'clsx';

export default function ModeSelector() {
  const { crossChainModes, selectedMode, setSelectedMode } = useStore();

  return (
    <div className="grid grid-cols-2 gap-4">
      {crossChainModes.map((mode) => (
        <button
          key={mode.id}
          type="button"
          onClick={() => setSelectedMode(mode)}
          className={clsx(
            'card text-left transition-all duration-200',
            selectedMode?.id === mode.id
              ? 'ring-2 ring-primary-500 bg-primary-50 dark:bg-primary-900/20'
              : 'hover:shadow-md cursor-pointer'
          )}
        >
          <div className="flex items-start justify-between">
            <div className="flex-1">
              <div className="flex items-center space-x-2 mb-2">
                <span className="text-2xl">{mode.icon}</span>
                <h3 className="font-semibold text-slate-900 dark:text-white">{mode.name}</h3>
              </div>
              <p className="text-sm text-slate-600 dark:text-slate-300">{mode.description}</p>
            </div>
            {selectedMode?.id === mode.id && (
              <Check className="w-5 h-5 text-primary-600 dark:text-primary-400 flex-shrink-0" />
            )}
          </div>
        </button>
      ))}
    </div>
  );
}
