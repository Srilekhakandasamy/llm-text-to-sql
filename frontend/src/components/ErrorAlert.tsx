import React from 'react';

export default function ErrorAlert({ message }: { message: string }) {
  return (
    <div className="mt-4 rounded border border-red-900 bg-red-950/40 p-3 text-red-200">
      {message}
    </div>
  );
}

