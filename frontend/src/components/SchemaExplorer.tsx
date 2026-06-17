import React, { useState } from 'react';
import { Database, Table, Key, ChevronDown, ChevronRight, HelpCircle } from 'lucide-react';

type SchemaInfo = {
  tables: Array<{
    name: string;
    columns: Array<{
      name: string;
      type: string;
      nullable?: boolean;
    }>;
  }>;
  foreign_keys?: Array<{
    from_table: string;
    from_column: string;
    to_table: string;
    to_column: string;
  }>;
};

type Props = {
  dbId: string;
  dbName: string;
  dbDescription?: string;
  schemaInfo?: SchemaInfo | string;
};

export default function SchemaExplorer({ dbId, dbName, dbDescription, schemaInfo }: Props) {
  const [expandedTables, setExpandedTables] = useState<Record<string, boolean>>({});

  // Parse schema info if string
  let parsedSchema: SchemaInfo | null = null;
  if (schemaInfo) {
    if (typeof schemaInfo === 'string') {
      try {
        parsedSchema = JSON.parse(schemaInfo);
      } catch (e) {
        parsedSchema = null;
      }
    } else {
      parsedSchema = schemaInfo;
    }
  }

  const toggleTable = (tableName: string) => {
    setExpandedTables((prev) => ({
      ...prev,
      [tableName]: !prev[tableName],
    }));
  };

  const isForeignKey = (tableName: string, colName: string) => {
    if (!parsedSchema?.foreign_keys) return false;
    return parsedSchema.foreign_keys.some(
      (fk) => fk.from_table === tableName && fk.from_column === colName
    );
  };

  const isPrimaryKey = (colName: string) => {
    return colName.toLowerCase() === 'id';
  };

  return (
    <div className="bg-slate-900/50 backdrop-blur-md border border-slate-800/80 rounded-xl p-4 shadow-xl">
      <div className="flex items-center gap-2 mb-3">
        <Database className="h-5 w-5 text-indigo-400" />
        <h3 className="font-semibold text-slate-100 text-sm tracking-wide uppercase">
          Schema Explorer
        </h3>
      </div>
      
      <div className="mb-4">
        <div className="text-xs font-semibold text-indigo-300 bg-indigo-950/40 border border-indigo-900/50 px-2 py-1 rounded inline-block">
          {dbName || dbId}
        </div>
        {dbDescription && (
          <p className="text-xs text-slate-400 mt-1.5 italic leading-relaxed">
            {dbDescription}
          </p>
        )}
      </div>

      {!parsedSchema || !parsedSchema.tables || parsedSchema.tables.length === 0 ? (
        <div className="text-xs text-slate-500 py-4 flex items-center gap-1.5 justify-center border border-dashed border-slate-800 rounded-lg">
          <HelpCircle className="h-4 w-4" />
          No schema loaded.
        </div>
      ) : (
        <div className="space-y-2 max-h-[300px] overflow-y-auto pr-1 custom-scrollbar">
          {parsedSchema.tables.map((table) => {
            const isExpanded = !!expandedTables[table.name];
            return (
              <div
                key={table.name}
                className="border border-slate-800/60 rounded-lg overflow-hidden bg-slate-950/40 hover:border-slate-700/50 transition-all duration-200"
              >
                <button
                  type="button"
                  onClick={() => toggleTable(table.name)}
                  className="w-full flex items-center justify-between p-2.5 text-left hover:bg-slate-800/30 transition-colors"
                >
                  <div className="flex items-center gap-2">
                    <Table className="h-4 w-4 text-slate-400" />
                    <span className="text-xs font-medium text-slate-200 font-mono">
                      {table.name}
                    </span>
                  </div>
                  {isExpanded ? (
                    <ChevronDown className="h-4 w-4 text-slate-500" />
                  ) : (
                    <ChevronRight className="h-4 w-4 text-slate-500" />
                  )}
                </button>

                {isExpanded && (
                  <div className="px-3 pb-2.5 pt-1 border-t border-slate-900 bg-slate-950/80">
                    <div className="space-y-1.5">
                      {table.columns.map((col) => {
                        const pk = isPrimaryKey(col.name);
                        const fk = isForeignKey(table.name, col.name);
                        return (
                          <div
                            key={col.name}
                            className="flex items-center justify-between text-[11px] py-1 border-b border-slate-900 last:border-b-0"
                          >
                            <div className="flex items-center gap-1.5 font-mono text-slate-300">
                              {pk && <Key className="h-3 w-3 text-amber-500 fill-amber-500/20" />}
                              {fk && <Key className="h-3 w-3 text-indigo-400 fill-indigo-400/20" />}
                              <span>{col.name}</span>
                            </div>
                            <span className="text-slate-500 uppercase text-[9px] font-mono font-semibold bg-slate-900 px-1.5 py-0.5 rounded">
                              {col.type}
                            </span>
                          </div>
                        );
                      })}
                    </div>
                  </div>
                )}
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}
