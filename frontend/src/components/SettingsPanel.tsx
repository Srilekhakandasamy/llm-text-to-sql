import React from 'react';
import { Sliders, HelpCircle, Eye, EyeOff, ShieldAlert } from 'lucide-react';

export type SettingsState = {
  engine: 'mock' | 'gemini' | 'local';
  geminiApiKey: string;
  maxRows: number;
  timeoutSeconds: number;
  temperature: number;
};

type Props = {
  settings: SettingsState;
  onChange: (settings: SettingsState) => void;
};

export default function SettingsPanel({ settings, onChange }: Props) {
  const [showKey, setShowKey] = React.useState(false);

  const updateSetting = <K extends keyof SettingsState>(key: K, value: SettingsState[K]) => {
    onChange({
      ...settings,
      [key]: value,
    });
  };

  return (
    <div className="bg-slate-900/50 backdrop-blur-md border border-slate-800/80 rounded-xl p-4 shadow-xl">
      <div className="flex items-center gap-2 mb-4">
        <Sliders className="h-5 w-5 text-indigo-400" />
        <h3 className="font-semibold text-slate-100 text-sm tracking-wide uppercase">
          Model & Execution Settings
        </h3>
      </div>

      <div className="space-y-4">
        {/* Engine Selector */}
        <div className="grid gap-1.5">
          <label className="text-xs font-semibold text-slate-300 flex items-center gap-1">
            <span>LLM Engine</span>
            <span className="group relative cursor-pointer">
              <HelpCircle className="h-3.5 w-3.5 text-slate-500 hover:text-indigo-400" />
              <span className="absolute bottom-full left-1/2 -translate-x-1/2 mb-2 w-48 bg-slate-950 text-[10px] text-slate-300 p-2 rounded-lg opacity-0 pointer-events-none group-hover:opacity-100 transition-opacity z-50 border border-slate-850 shadow-2xl">
                Mock Mode matches standard prompts immediately. Gemini runs live in the cloud. Local runs CodeLlama on your GPU (requires high VRAM).
              </span>
            </span>
          </label>
          <select
            value={settings.engine}
            onChange={(e) => updateSetting('engine', e.target.value as any)}
            className="bg-slate-950 border border-slate-800 rounded-lg p-2 text-xs text-slate-100 focus:outline-none focus:border-indigo-500 font-medium"
          >
            <option value="mock">Mock Engine (Offline/Quick Demo)</option>
            <option value="gemini">Gemini API (Cloud - Fast)</option>
            <option value="local">CodeLlama 7B (Local - GPU Required)</option>
          </select>
        </div>

        {/* Gemini API Key input */}
        {settings.engine === 'gemini' && (
          <div className="grid gap-1.5 animate-fadeIn">
            <label className="text-xs font-semibold text-slate-300 flex items-center justify-between">
              <span>Gemini API Key</span>
              <a
                href="https://aistudio.google.com/"
                target="_blank"
                rel="noreferrer"
                className="text-[10px] text-indigo-400 hover:underline"
              >
                Get Free Key
              </a>
            </label>
            <div className="relative">
              <input
                type={showKey ? 'text' : 'password'}
                value={settings.geminiApiKey}
                onChange={(e) => updateSetting('geminiApiKey', e.target.value)}
                placeholder="Enter Gemini API key..."
                className="w-full bg-slate-950 border border-slate-800 rounded-lg pl-3 pr-10 py-2 text-xs text-slate-100 font-mono focus:outline-none focus:border-indigo-500"
              />
              <button
                type="button"
                onClick={() => setShowKey(!showKey)}
                className="absolute right-3 top-1/2 -translate-y-1/2 text-slate-500 hover:text-slate-300"
              >
                {showKey ? <EyeOff className="h-4 w-4" /> : <Eye className="h-4 w-4" />}
              </button>
            </div>
            {settings.geminiApiKey.trim() === '' && (
              <div className="text-[10px] text-amber-500 flex items-center gap-1 mt-0.5">
                <ShieldAlert className="h-3 w-3" />
                API key required for live cloud generations.
              </div>
            )}
          </div>
        )}

        {/* Separator */}
        <hr className="border-slate-800/80" />

        {/* Sliders and limits */}
        <div className="grid grid-cols-2 gap-4">
          <div className="grid gap-1.5">
            <label className="text-xs font-semibold text-slate-300">
              Max Rows ({settings.maxRows})
            </label>
            <input
              type="range"
              min={1}
              max={100}
              value={settings.maxRows}
              onChange={(e) => updateSetting('maxRows', Number(e.target.value))}
              className="accent-indigo-500 bg-slate-950 h-1.5 rounded-lg appearance-none cursor-pointer"
            />
          </div>

          <div className="grid gap-1.5">
            <label className="text-xs font-semibold text-slate-300">
              Temperature ({settings.temperature.toFixed(2)})
            </label>
            <input
              type="range"
              min={0}
              max={1}
              step={0.05}
              value={settings.temperature}
              onChange={(e) => updateSetting('temperature', Number(e.target.value))}
              className="accent-indigo-500 bg-slate-950 h-1.5 rounded-lg appearance-none cursor-pointer"
            />
          </div>
        </div>

        <div className="grid gap-1.5">
          <label className="text-xs font-semibold text-slate-300">
            Query Timeout (seconds: {settings.timeoutSeconds})
          </label>
          <input
            type="range"
            min={5}
            max={120}
            value={settings.timeoutSeconds}
            onChange={(e) => updateSetting('timeoutSeconds', Number(e.target.value))}
            className="accent-indigo-500 bg-slate-950 h-1.5 rounded-lg appearance-none cursor-pointer"
          />
        </div>
      </div>
    </div>
  );
}
