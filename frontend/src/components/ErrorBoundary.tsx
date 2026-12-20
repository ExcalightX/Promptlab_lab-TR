import { Component, type ErrorInfo, type ReactNode } from "react";
import { UNEXPECTED_ERROR } from "../api/errors";
import { Alert } from "./ui/Alert";

type ErrorBoundaryProps = {
  children: ReactNode;
};

type ErrorBoundaryState = {
  hasError: boolean;
};

export class ErrorBoundary extends Component<ErrorBoundaryProps, ErrorBoundaryState> {
  state: ErrorBoundaryState = { hasError: false };

  static getDerivedStateFromError(): ErrorBoundaryState {
    return { hasError: true };
  }

  componentDidCatch(error: Error, info: ErrorInfo): void {
    console.error("Beklenmeyen arayüz hatası", error.name, info.componentStack);
  }

  render(): ReactNode {
    if (this.state.hasError) {
      return (
        <main className="mx-auto max-w-3xl px-4 py-8">
          <h1 className="text-2xl text-primary-700">Bir sorun oluştu</h1>
          <Alert tone="error">{UNEXPECTED_ERROR}</Alert>
        </main>
      );
    }
    return this.props.children;
  }
}
