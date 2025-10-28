import { createContext, useContext, useState, ReactNode, useEffect } from 'react';

export interface CustomPage {
  id: string;
  name: string;
  icon: string;
  createdAt: string;
  updatedAt: string;
  toolType: 'list' | 'table' | 'cards' | null;
  prompt: string;
  data: any;
  isArchived?: boolean;
  shareUrl?: string;
}

interface CustomPagesContextType {
  pages: CustomPage[];
  archivedPages: CustomPage[];
  currentPageId: string | null;
  createPage: (name: string, icon: string) => CustomPage;
  deletePage: (id: string) => void;
  updatePage: (id: string, updates: Partial<CustomPage>) => void;
  renamePage: (id: string, newName: string) => void;
  archivePage: (id: string) => void;
  unarchivePage: (id: string) => void;
  sharePage: (id: string) => string;
  selectPage: (id: string) => void;
  getCurrentPage: () => CustomPage | null;
  closePage: () => void;
}

const CustomPagesContext = createContext<CustomPagesContextType | undefined>(undefined);

const STORAGE_KEY = 'custom-pages';

export function CustomPagesProvider({ children }: { children: ReactNode }) {
  const [allPages, setAllPages] = useState<CustomPage[]>(() => {
    try {
      const saved = localStorage.getItem(STORAGE_KEY);
      return saved ? JSON.parse(saved) : [];
    } catch {
      return [];
    }
  });
  const [currentPageId, setCurrentPageId] = useState<string | null>(null);

  // Auto-save pages
  useEffect(() => {
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(allPages));
    } catch (error) {
      console.error('Failed to save custom pages:', error);
    }
  }, [allPages]);

  const createPage = (name: string, icon: string): CustomPage => {
    const newPage: CustomPage = {
      id: `page-${Date.now()}`,
      name,
      icon,
      createdAt: new Date().toISOString(),
      updatedAt: new Date().toISOString(),
      toolType: null,
      prompt: '',
      data: null,
    };
    
    setAllPages(prev => [newPage, ...prev]);
    setCurrentPageId(newPage.id);
    return newPage;
  };

  const deletePage = (id: string) => {
    setAllPages(prev => prev.filter(p => p.id !== id));
    if (currentPageId === id) {
      setCurrentPageId(null);
    }
  };

  const updatePage = (id: string, updates: Partial<CustomPage>) => {
    setAllPages(prev =>
      prev.map(p => p.id === id ? { ...p, ...updates, updatedAt: new Date().toISOString() } : p)
    );
  };

  const selectPage = (id: string) => {
    setCurrentPageId(id);
  };

  const getCurrentPage = (): CustomPage | null => {
    // Search in all pages (both active and archived)
    return allPages.find(p => p.id === currentPageId) || null;
  };

  const closePage = () => {
    setCurrentPageId(null);
  };

  const renamePage = (id: string, newName: string) => {
    updatePage(id, { name: newName });
  };

  const archivePage = (id: string) => {
    updatePage(id, { isArchived: true });
    if (currentPageId === id) {
      setCurrentPageId(null);
    }
  };

  const unarchivePage = (id: string) => {
    updatePage(id, { isArchived: false });
  };

  const sharePage = (id: string): string => {
    const shareUrl = `${window.location.origin}/shared/${id}`;
    updatePage(id, { shareUrl });
    return shareUrl;
  };

  const archivedPages = allPages.filter(p => p.isArchived);
  const activePages = allPages.filter(p => !p.isArchived);

  return (
    <CustomPagesContext.Provider
      value={{
        pages: activePages,
        archivedPages,
        currentPageId,
        createPage,
        deletePage,
        updatePage,
        renamePage,
        archivePage,
        unarchivePage,
        sharePage,
        selectPage,
        getCurrentPage,
        closePage,
      }}
    >
      {children}
    </CustomPagesContext.Provider>
  );
}

export function useCustomPages() {
  const context = useContext(CustomPagesContext);
  if (!context) {
    throw new Error('useCustomPages must be used within CustomPagesProvider');
  }
  return context;
}
