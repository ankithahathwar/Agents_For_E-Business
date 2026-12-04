import { useState, useRef, useEffect, useMemo } from 'react';
import './App.css';

// =====================================================================
// GLOBAL FULL-STACK ROUTING CONFIGURATION
// =====================================================================
const API_BASE = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";

const HERO_IMAGE =
  "https://images.unsplash.com/photo-1509631179647-0177331693ae?auto=format&fit=crop&q=85&w=1600";

const COLLECTION_SHOWCASE = [
  {
    id: 'Gowns',
    label: 'Gowns',
    tagline: 'Evening & Bridal Couture',
    image: '/collections/gowns.jpg'
  },
  {
    id: 'Sarees',
    label: 'Sarees',
    tagline: 'Heritage Silk & Drapes',
    image: '/collections/sarees.jpg'
  },
  {
    id: 'Suits - Men',
    label: 'Suits · Men',
    tagline: 'Bespoke Tailored Cuts',
    image: '/collections/suits-men.jpg'
  },
  {
    id: 'Suits - Women',
    label: 'Suits · Women',
    tagline: 'Structured Power Silhouettes',
    image: '/collections/suits-women.jpg'
  },
  {
    id: 'Coats - Men',
    label: 'Coats · Men',
    tagline: 'Architectural Outerwear',
    image: '/collections/coats-men.jpg'
  },
  {
    id: 'Coats - Women',
    label: 'Coats · Women',
    tagline: 'Draped Cashmere & Wool',
    image: '/collections/coats-women.jpg'
  },
  {
    id: 'Scarfs - Men',
    label: 'Scarfs · Men',
    tagline: 'Fine Woven Accents',
    image: '/collections/scarfs-men.jpg'
  },
  {
    id: 'Scarfs - Women',
    label: 'Scarfs · Women',
    tagline: 'Silk & Pashmina Wraps',
    image: '/collections/scarfs-women.jpg'
  },
  {
    id: 'Bespoke Fabrics',
    label: 'Bespoke Fabrics',
    tagline: 'Raw Yardage by the Meter',
    image: '/collections/fabrics.jpg'
  }
];

const AGENT_QUICK_PROMPTS = [
  'Evening Gowns',
  'Silk Sarees',
  "Men's Suits",
  'Cashmere'
];

function BoutiqueEmblem({ className = '' }) {
  return (
    <svg
      className={className}
      viewBox="0 0 40 40"
      fill="none"
      stroke="currentColor"
      strokeWidth="1.75"
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden="true"
    >
      {/* Stylized couture hanger & flowing silk ribbon */}
      <path d="M20 7c-2 0-3.2 1.3-3.2 2.8 0 1.4 1 2.2 2.4 2.9l.8.4v2.4" />
      <path d="M20 15.5L6.5 24.8c-1.1.7-.6 2.4.7 2.4h25.6c1.3 0 1.8-1.7.7-2.4L20 15.5z" />
      <path d="M13 31.5c2.2-1.4 4.6-1.4 7 0 2.4 1.4 4.8 1.4 7 0" opacity="0.65" />
    </svg>
  );
}

function MarcoCharacter({ className = '', mode = 'idle' }) {
  return (
    <svg
      className={`marco-char mode-${mode} ${className}`}
      viewBox="0 0 48 52"
      fill="none"
      stroke="currentColor"
      strokeWidth="1.85"
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden="true"
    >
      {/* Thinking dots when Marco is thinking */}
      {mode === 'thinking' && (
        <g className="marco-think-dots">
          <circle cx="33" cy="8" r="1.4" fill="currentColor" stroke="none" className="dot-1" />
          <circle cx="38" cy="5.5" r="1.8" fill="currentColor" stroke="none" className="dot-2" />
        </g>
      )}
      <g className="marco-body-group">
        {/* Hanger hook */}
        <path d="M24 6c-2.1 0-3.4 1.3-3.4 2.9 0 1.4 1 2.2 2.5 2.9l.9.4v2.3" />
        {/* Hanger shoulders */}
        <path d="M24 14.5L10.5 24c-1.1.7-.6 2.4.7 2.4h25.6c1.3 0 1.8-1.7.7-2.4L24 14.5z" />
        {/* Left & Right Arms */}
        <path d="M11 25.5c-2.8 1.2-4.6 3.2-5.4 5.8" className="marco-arm-left" />
        <path
          d={mode === 'thinking' ? 'M37 25.5c2.2-2.6 1.5-6.2-1.4-7.8' : 'M37 25.5c2.8-1.2 4.6-3.4 5.4-6.2'}
          className="marco-arm-right"
        />
        {/* Left & Right Legs */}
        <path d="M19.5 26.5l-2.2 13.5-2.8 1.5" className="marco-leg-left" />
        <path d="M28.5 26.5l2.2 13.5 2.8 1.5" className="marco-leg-right" />
      </g>
    </svg>
  );
}

const MENU_CATEGORIES = [
  { id: 'Gowns', label: 'Gowns' },
  { id: 'Sarees', label: 'Sarees' },
  { id: 'Suits - Men', label: 'Suits · Men' },
  { id: 'Suits - Women', label: 'Suits · Women' },
  { id: 'Coats - Men', label: 'Coats · Men' },
  { id: 'Coats - Women', label: 'Coats · Women' },
  { id: 'Scarfs - Men', label: 'Scarfs · Men' },
  { id: 'Scarfs - Women', label: 'Scarfs · Women' },
  { id: 'Bespoke Fabrics', label: 'Bespoke Fabrics' },
  { id: 'All', label: 'All Pieces' }
];

function App() {
  const [theme, setTheme] = useState(() => {
    try {
      return localStorage.getItem('ab_theme') || 'dark';
    } catch {
      return 'dark';
    }
  });

  // Multi-page / view state: 'atelier' | 'lookbook' | 'craft'
  const [activePage, setActivePage] = useState('atelier');

  // Collection & Product states — null means no full catalog dump on load
  const [catalog, setCatalog] = useState([]);
  const [filteredCategory, setFilteredCategory] = useState(null);
  const [selectedProductId, setSelectedProductId] = useState(null);
  const [searchQuery, setSearchQuery] = useState('');
  const [isSearchOpen, setIsSearchOpen] = useState(false);
  const [isCatalogLoading, setIsCatalogLoading] = useState(true);

  // Customization Configuration States
  const [activeFabric, setActiveFabric] = useState(null);
  const [activeLining, setActiveLining] = useState(null);
  const [activeColor, setActiveColor] = useState(null);
  const [highlightedFabricId, setHighlightedFabricId] = useState(null);
  const [visibleCount, setVisibleCount] = useState(24);

  // Cart & Notification States
  const [cart, setCart] = useState([]);
  const [isCartOpen, setIsCartOpen] = useState(false);
  const [backendError, setBackendError] = useState(null);
  const [toast, setToast] = useState(null);

  // Floating Marco Stylist States
  const [isChatOpen, setIsChatOpen] = useState(false);
  const [isPromptDismissed, setIsPromptDismissed] = useState(false);
  const [isHeaderVisible, setIsHeaderVisible] = useState(true);
  const [messages, setMessages] = useState([
    {
      role: 'assistant',
      content:
        "Welcome to Agent Boutique. I am Marco, your personal stylist. Tell me the occasion or silhouette you have in mind, and we will curate it together."
    }
  ]);
  const [input, setInput] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [sessionId] = useState(() => 'session_' + Math.random().toString(36).substring(2, 11));

  const chatEndRef = useRef(null);
  const searchInputRef = useRef(null);
  const roomsRef = useRef(null);
  const lastScrollY = useRef(0);

  // Auto-hide header gently when scrolling down, reappear when scrolling up
  useEffect(() => {
    const onScroll = () => {
      const currentY = window.scrollY;
      if (currentY < 60) {
        setIsHeaderVisible(true);
      } else if (currentY > lastScrollY.current + 8) {
        setIsHeaderVisible(false);
      } else if (currentY < lastScrollY.current - 8) {
        setIsHeaderVisible(true);
      }
      lastScrollY.current = currentY;
    };
    window.addEventListener('scroll', onScroll, { passive: true });
    return () => window.removeEventListener('scroll', onScroll);
  }, []);

  // Slow, graceful scroll-reveal for sections & cards
  useEffect(() => {
    const elements = document.querySelectorAll('.reveal-up');
    if (!elements.length) return;
    const observer = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) {
            entry.target.classList.add('is-visible');
            observer.unobserve(entry.target);
          }
        });
      },
      { threshold: 0.08, rootMargin: '0px 0px -30px 0px' }
    );
    elements.forEach((el) => observer.observe(el));
    return () => observer.disconnect();
  }, [activePage, filteredCategory, selectedProductId, catalog.length]);

  useEffect(() => {
    document.documentElement.setAttribute('data-theme', theme);
    try {
      localStorage.setItem('ab_theme', theme);
    } catch {
      // ignore storage errors
    }
  }, [theme]);

  useEffect(() => {
    if (isSearchOpen) {
      searchInputRef.current?.focus();
    }
  }, [isSearchOpen]);

  const showToast = (message, tone = 'success') => {
    setToast({ message, tone });
    setTimeout(() => setToast(null), 4000);
  };

  useEffect(() => {
    fetch(`${API_BASE}/api/products`)
      .then((res) => {
        if (!res.ok) throw new Error(`HTTP Error Status: ${res.status}`);
        return res.json();
      })
      .then((data) => {
        if (Array.isArray(data)) {
          setCatalog(data);
          setBackendError(null);
        } else {
          setBackendError("Database returned an invalid layout map structure.");
        }
      })
      .catch((err) => {
        console.error("Database sync disruption:", err);
        if (API_BASE.includes("localhost") || API_BASE.includes("127.0.0.1")) {
          setBackendError(
            "Cannot connect to your local FastAPI server. Make sure 'uvicorn main:app --reload' is running on port 8000."
          );
        } else {
          setBackendError(
            "Connecting to cloud server... Render's free tier spins down after inactivity. Please wait 40-60 seconds for the server to wake up, then click retry."
          );
        }
      })
      .finally(() => setIsCatalogLoading(false));
  }, []);

  useEffect(() => {
    if (isChatOpen) {
      chatEndRef.current?.scrollIntoView({ behavior: 'smooth' });
    }
  }, [messages, isChatOpen]);

  const parseMatrix = (matrixData) => {
    if (!matrixData) return { fabrics: [], buttons: [], lining_options: [] };
    try {
      return typeof matrixData === 'string' ? JSON.parse(matrixData) : matrixData;
    } catch {
      return { fabrics: [], buttons: [], lining_options: [] };
    }
  };

  const formatPrice = (val) => (val ? `$${Number(val).toLocaleString()}` : '$1,499');

  const handleProductSelect = (productId) => {
    const product = catalog.find((p) => p.base_product_id === productId);
    if (product) {
      const matrix = parseMatrix(product.customization_matrix);
      setSelectedProductId(productId);
      setFilteredCategory(product.category);
      setActiveFabric(matrix.fabrics?.[0] || null);
      setActiveLining(matrix.lining_options?.[0] || "Standard Unlined Layout");
      setActiveColor(matrix.colors?.[0] || null);
      window.scrollTo({ top: 0, behavior: 'smooth' });
    }
  };

  const handleBotNavigation = (textLabel, linkTarget) => {
    if (!Array.isArray(catalog)) return;
    const cleanTarget = linkTarget.toLowerCase().trim();
    const cleanLabel = textLabel.toLowerCase().trim();

    // 1. Add currently configured garment to bag (resolving from selectedProductId, link slug, or recent chat)
    if (cleanTarget.includes('add-to-bag') || cleanTarget.includes('add_to_bag') || cleanLabel.includes('add configured') || cleanLabel === 'add to bag') {
      const slug = cleanTarget.split('/').filter(Boolean).pop() || '';
      let resolvedId =
        selectedProductId ||
        catalog.find((p) => (p.base_product_id || '').toLowerCase() === slug)?.base_product_id ||
        null;

      if (!resolvedId && Array.isArray(messages)) {
        for (let i = messages.length - 1; i >= 0 && !resolvedId; i--) {
          const text = (messages[i].content || '').toLowerCase();
          const byName = catalog.find((p) => p.name && text.includes(p.name.toLowerCase()));
          if (byName) {
            resolvedId = byName.base_product_id;
          }
        }
      }

      if (resolvedId) {
        if (!selectedProductId) handleProductSelect(resolvedId);
        handleAddToCart('apparel', null, 3, resolvedId);
      } else {
        showToast('Select a garment silhouette first to add it to your bag', 'error');
        setIsCartOpen(true);
      }
      return;
    }

    // 2. Open bag drawer directly
    if (cleanTarget === '/bag' || cleanTarget.endsWith('/bag') || cleanLabel.includes('open bag') || cleanLabel.includes('open your bag') || cleanLabel === 'view bag') {
      setIsCartOpen(true);
      return;
    }

    // 3. Lining selection
    if (cleanTarget.includes('lining') || cleanTarget.includes('apply lining')) {
      if (selectedProductId) {
        const product = catalog.find((p) => p.base_product_id === selectedProductId);
        const matrix = parseMatrix(product?.customization_matrix);
        const targetOptionMatch = matrix.lining_options?.find(
          (opt) =>
            cleanLabel.includes(opt.toLowerCase()) ||
            opt.toLowerCase().includes(cleanLabel.replace('apply ', ''))
        );
        if (targetOptionMatch) {
          setActiveLining(targetOptionMatch);
          showToast(`Lining set to ${targetOptionMatch}`);
          sendChatText(`I selected ${targetOptionMatch}`);
          return;
        }
      }
      const fallbackLining = textLabel.replace(/Apply\s+/i, '');
      setActiveLining(fallbackLining);
      showToast(`Lining set to ${fallbackLining}`);
      sendChatText(`I selected ${fallbackLining}`);
      return;
    }

    // 4. Fabric selection or Bespoke Fabrics vault
    if (cleanTarget.includes('fabric')) {
      const standaloneMatch = cleanTarget.match(/\/fabric\/(fabric_[a-z0-9_]+)/);
      if (standaloneMatch) {
        setFilteredCategory('Bespoke Fabrics');
        setHighlightedFabricId(standaloneMatch[1]);
        setSelectedProductId(null);
        return;
      }
      if (selectedProductId) {
        const product = catalog.find((p) => p.base_product_id === selectedProductId);
        const matrix = parseMatrix(product?.customization_matrix);
        const fabricMatch = matrix.fabrics?.find(
          (f) => textLabel.includes(f.name) || f.name.toLowerCase().includes(cleanLabel.replace('apply ', ''))
        );
        if (fabricMatch) {
          setActiveFabric(fabricMatch);
          showToast(`Fabric set to ${fabricMatch.name}`);
          sendChatText(`Apply ${fabricMatch.name}`);
          return;
        }
      }
      setFilteredCategory('Bespoke Fabrics');
      setHighlightedFabricId(null);
      setSelectedProductId(null);
      return;
    }

    // 5. Category / collection navigation (e.g. "View Bridal Gowns", "View Wedding Sarees", "View Men's Wedding Suits")
    const isCategoryIntent =
      cleanLabel.startsWith('view ') ||
      cleanLabel.startsWith('browse ') ||
      cleanLabel.startsWith('explore ');

    if (isCategoryIntent) {
      const catMatch = MENU_CATEGORIES.find((c) => {
        const parts = c.id.toLowerCase().split(' - ');
        return parts.every((part) => cleanLabel.includes(part) || cleanTarget.includes(part));
      }) || MENU_CATEGORIES.find((c) => {
        const noun = c.id.toLowerCase().split(' - ')[0];
        return cleanLabel.includes(noun) || cleanTarget.includes(noun);
      });

      if (catMatch) {
        handleCategoryClick(catMatch.id);
        sendChatText(textLabel);
        return;
      }
    }

    // 6. Explicit selection link (/choose/<id> or "Choose Option ...") vs view-only preview (/shop/<id>)
    const isExplicitChoose =
      cleanTarget.includes('/choose/') ||
      cleanLabel.startsWith('choose ') ||
      cleanLabel.startsWith('select ');

    const targetSlug = cleanTarget.split('/').filter(Boolean).pop() || '';
    const matchedItem = catalog.find((item) => {
      const pid = (item.base_product_id || '').toLowerCase();
      const pname = (item.name || '').toLowerCase();
      return (
        (targetSlug && pid === targetSlug) ||
        pname === cleanLabel ||
        (pname.length > 3 && cleanLabel.includes(pname))
      );
    });

    if (matchedItem) {
      handleProductSelect(matchedItem.base_product_id);
      if (isExplicitChoose) {
        sendChatText(`I choose ${matchedItem.name}`);
      } else {
        showToast(`Previewing ${matchedItem.name}`);
      }
    }
  };

  const formatAndParseChatText = (text) => {
    const scrubbedText = text.replace(/\*\*/g, '').replace(/\*/g, '•');
    const regex = /\[([^\]]+)\]\(([^)]+)\)/g;
    const parts = [];
    let lastIndex = 0;
    let match;

    while ((match = regex.exec(scrubbedText)) !== null) {
      if (match.index > lastIndex) {
        parts.push(scrubbedText.substring(lastIndex, match.index));
      }
      const label = match[1];
      const link = match[2];
      parts.push(
        <button
          key={match.index}
          type="button"
          onClick={() => handleBotNavigation(label, link)}
          className="showroom-inline-link"
        >
          {label}
        </button>
      );
      lastIndex = regex.lastIndex;
    }
    if (lastIndex < scrubbedText.length) {
      parts.push(scrubbedText.substring(lastIndex));
    }
    return parts.length > 0 ? parts : scrubbedText;
  };

  const sendChatText = async (textToSend) => {
    const trimmed = textToSend.trim();
    if (!trimmed || isLoading) return;

    setMessages((prev) => [...prev, { role: 'user', content: trimmed }]);
    setIsLoading(true);

    try {
      const response = await fetch(`${API_BASE}/api/chat`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ user_message: trimmed, session_id: sessionId })
      });
      const data = await response.json();
      setMessages((prev) => [...prev, { role: 'assistant', content: data.reply }]);
    } catch {
      setMessages((prev) => [
        ...prev,
        {
          role: 'assistant',
          content: "Server interaction break. Please verify the backend pipeline is running."
        }
      ]);
    } finally {
      setIsLoading(false);
    }
  };

  const handleSendMessage = async (e) => {
    e.preventDefault();
    if (!input.trim() || isLoading) return;
    const userText = input;
    setInput('');
    await sendChatText(userText);
  };

  const handleAddToCart = (type, fabricData = null, customLength = 3, overrideProductId = null) => {
    if (type === 'apparel') {
      const targetId = overrideProductId || selectedProductId;
      const product = catalog.find((p) => p.base_product_id === targetId);
      if (!product) {
        showToast('Could not locate garment in catalog', 'error');
        return;
      }
      const matrix = parseMatrix(product.customization_matrix);
      const chosenFabric = activeFabric || matrix.fabrics?.[0] || null;
      const chosenLining = activeLining || matrix.lining_options?.[0] || "Standard Unlined Layout";
      const chosenColor = activeColor?.name || matrix.colors?.[0]?.name || null;
      const itemPrice = formatPrice(matrix.base_price);

      setCart((prevCart) => {
        const existingIndex = prevCart.findIndex(
          (item) =>
            item.id === product.base_product_id &&
            item.fabric?.name === chosenFabric?.name &&
            item.lining === chosenLining &&
            item.color === chosenColor
        );
        if (existingIndex > -1) {
          const updated = [...prevCart];
          updated[existingIndex] = {
            ...updated[existingIndex],
            quantity: updated[existingIndex].quantity + 1
          };
          return updated;
        }
        return [
          ...prevCart,
          {
            type: 'apparel',
            id: product.base_product_id,
            name: product.name,
            category: product.category,
            fabric: chosenFabric,
            color: chosenColor,
            lining: chosenLining,
            quantity: 1,
            price: itemPrice
          }
        ];
      });
      showToast(`${product.name} added to your bag`);
    } else if (type === 'fabric_only' && fabricData) {
      setCart((prevCart) => {
        const existingIndex = prevCart.findIndex(
          (item) =>
            item.type === 'fabric_only' &&
            item.name === fabricData.name &&
            item.length === customLength
        );
        if (existingIndex > -1) {
          const updated = [...prevCart];
          updated[existingIndex] = {
            ...updated[existingIndex],
            quantity: updated[existingIndex].quantity + 1
          };
          return updated;
        }
        return [
          ...prevCart,
          {
            type: 'fabric_only',
            name: fabricData.name,
            length: customLength,
            parentCategory: fabricData.parentCategory,
            quantity: 1,
            price: `$${(customLength * (fabricData.price_per_meter || 45)).toFixed(2)}`
          }
        ];
      });
      showToast(`${fabricData.name} (${customLength}m) added to your bag`);
    }
    setIsCartOpen(true);
  };

  const handleConfirmOrderSubmit = async () => {
    if (cart.length === 0) return;

    try {
      const response = await fetch(`${API_BASE}/api/orders`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          session_id: sessionId,
          items: cart
        })
      });

      if (!response.ok) throw new Error("Database transaction rejected.");

      const resData = await response.json();

      setMessages((prev) => [
        ...prev,
        {
          role: 'assistant',
          content: `Splendid! I have officially processed your custom layouts. Your bespoke configuration is logged under Confirmation Reference #ORDER-00${resData.order_id}. Our tailors have been notified.`
        }
      ]);

      setCart([]);
      setIsCartOpen(false);
      showToast(`Order #00${resData.order_id} confirmed and archived`, 'success');
    } catch {
      showToast("Could not save order. Please check your connection.", 'error');
    }
  };

  const handleRemoveFromCart = (index) => {
    setCart((prev) => prev.filter((_, i) => i !== index));
  };

  const categoryCounts = useMemo(() => {
    const counts = { All: catalog.length };
    catalog.forEach((p) => {
      counts[p.category] = (counts[p.category] || 0) + 1;
    });
    return counts;
  }, [catalog]);

  const hasSearch = searchQuery.trim().length > 0;
  const shouldShowCollection = filteredCategory !== null || hasSearch;

  const visibleProducts = useMemo(() => {
    if (!shouldShowCollection) return [];
    const q = searchQuery.trim().toLowerCase();
    return catalog.filter((p) => {
      const matchesSearch =
        !q ||
        (p.name || '').toLowerCase().includes(q) ||
        (p.category || '').toLowerCase().includes(q) ||
        (p.description || '').toLowerCase().includes(q);
      if (!filteredCategory || filteredCategory === 'All') return matchesSearch;
      if (filteredCategory === 'Bespoke Fabrics') {
        return p.category === 'Bespoke Fabrics' && matchesSearch;
      }
      return p.category === filteredCategory && matchesSearch;
    });
  }, [catalog, filteredCategory, searchQuery, shouldShowCollection]);

  const fabricProducts = useMemo(() => {
    const q = searchQuery.trim().toLowerCase();
    return catalog.filter((p) => {
      if (p.category !== 'Bespoke Fabrics') return false;
      if (!q) return true;
      return (
        (p.name || '').toLowerCase().includes(q) ||
        (p.description || '').toLowerCase().includes(q)
      );
    });
  }, [catalog, searchQuery]);

  const selectedProduct = useMemo(
    () => catalog.find((p) => p.base_product_id === selectedProductId),
    [catalog, selectedProductId]
  );

  const activeMatrix = useMemo(
    () => (selectedProduct ? parseMatrix(selectedProduct.customization_matrix) : null),
    [selectedProduct]
  );

  const getImagePlaceholder = (name, category) => {
    const title = (name || '').toLowerCase();
    const cat = (category || '').toLowerCase();
    if (cat.includes('suit')) {
      return title.includes('women') || cat.includes('women')
        ? "/collections/suits-women.jpg"
        : "/collections/suits-men.jpg";
    }
    if (cat.includes('gown')) {
      return "/collections/gowns.jpg";
    }
    if (cat.includes('saree')) {
      return "/collections/sarees.jpg";
    }
    if (cat.includes('coat')) {
      return title.includes('women') || cat.includes('women')
        ? "/collections/coats-women.jpg"
        : "/collections/coats-men.jpg";
    }
    if (cat.includes('scarf')) {
      return title.includes('women') || cat.includes('women')
        ? "/collections/scarfs-women.jpg"
        : "/collections/scarfs-men.jpg";
    }
    if (cat.includes('fabric')) {
      return "/collections/fabrics.jpg";
    }
    return "/collections/gowns.jpg";
  };

  const totalCartItemsCount = cart.reduce((acc, item) => acc + item.quantity, 0);

  const handleCategoryClick = (cat) => {
    setFilteredCategory(cat);
    setSelectedProductId(null);
    setHighlightedFabricId(null);
    setVisibleCount(24);
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };

  const handlePageSwitch = (page) => {
    setActivePage(page);
    setSelectedProductId(null);
    setFilteredCategory(null);
    setSearchQuery('');
    setHighlightedFabricId(null);
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };

  return (
    <div className="maison-shell">
      {/* BAR-FREE FLOATING BRAND HEADER (Auto-hides on scroll down) */}
      <header className={`maison-floating-header ${isHeaderVisible ? '' : 'header-hidden'}`}>
        <button type="button" className="maison-brand" onClick={() => handlePageSwitch('atelier')}>
          <BoutiqueEmblem className="brand-crest" />
          <div className="brand-text-stack">
            <span className="maison-brand-name">Agent Boutique</span>
            <span className="maison-brand-sub">Maison de Couture</span>
          </div>
        </button>

        {/* Floating Page Links (No Bar!) */}
        <nav className="maison-floating-links" aria-label="Primary Pages">
          <button
            type="button"
            className={`nav-text-link ${activePage === 'atelier' && !shouldShowCollection && !selectedProduct ? 'active' : ''}`}
            onClick={() => handlePageSwitch('atelier')}
          >
            Atelier
          </button>
          <button
            type="button"
            className={`nav-text-link ${activePage === 'lookbook' && !shouldShowCollection && !selectedProduct ? 'active' : ''}`}
            onClick={() => handlePageSwitch('lookbook')}
          >
            Lookbook
          </button>
          <button
            type="button"
            className={`nav-text-link ${filteredCategory === 'Bespoke Fabrics' ? 'active' : ''}`}
            onClick={() => handleCategoryClick('Bespoke Fabrics')}
          >
            Fabrics
          </button>
          <button
            type="button"
            className={`nav-text-link ${activePage === 'craft' && !shouldShowCollection && !selectedProduct ? 'active' : ''}`}
            onClick={() => handlePageSwitch('craft')}
          >
            Craft
          </button>
        </nav>

        {/* Floating Corner Controls */}
        <div className="maison-corner-actions">
          {isSearchOpen ? (
            <div className="maison-search-float">
              <input
                ref={searchInputRef}
                type="text"
                placeholder="Search gowns, sarees, suits..."
                value={searchQuery}
                onChange={(e) => {
                  setSearchQuery(e.target.value);
                  if (selectedProductId) setSelectedProductId(null);
                }}
              />
              <button
                type="button"
                className="maison-icon-close"
                onClick={() => {
                  setSearchQuery('');
                  setIsSearchOpen(false);
                }}
                aria-label="Close search"
              >
                ×
              </button>
            </div>
          ) : (
            <button
              type="button"
              className="maison-float-chip"
              onClick={() => setIsSearchOpen(true)}
            >
              Search
            </button>
          )}

          <button
            type="button"
            className="maison-float-chip"
            onClick={() => setTheme((t) => (t === 'dark' ? 'light' : 'dark'))}
          >
            {theme === 'dark' ? 'Bright' : 'Noir'}
          </button>

          <button
            type="button"
            className="maison-float-chip bag-chip"
            onClick={() => setIsCartOpen(true)}
          >
            <span>Bag</span>
            {totalCartItemsCount > 0 && <span className="bag-count-badge">{totalCartItemsCount}</span>}
          </button>
        </div>
      </header>

      {/* MAIN CONTENT */}
      <main className="maison-canvas">
        {backendError ? (
          <div className="floating-error-card">
            <h4>Showroom Connection Status</h4>
            <p>{backendError}</p>
            <button type="button" className="maison-primary-btn" onClick={() => window.location.reload()}>
              Retry Connection
            </button>
          </div>
        ) : selectedProduct ? (
          /* BESPOKE GARMENT STUDIO VIEW */
          <section className="product-detail-stage">
            <button type="button" className="maison-back-link" onClick={() => setSelectedProductId(null)}>
              Back to {filteredCategory || 'Collection'}
            </button>

            <div className="floating-detail-card">
              <div className="detail-visual-wrap">
                <img
                  src={activeColor?.image || selectedProduct.image_url || getImagePlaceholder(selectedProduct.name, selectedProduct.category)}
                  alt={selectedProduct.name}
                  className="detail-img"
                />
              </div>

              <div className="detail-info">
                <span className="floating-cat-chip">{selectedProduct.category}</span>
                <h1 className="detail-title">{selectedProduct.name}</h1>
                <p className="description-text">{selectedProduct.description}</p>

                <div className="floating-spec-summary">
                  {activeColor && (
                    <div className="spec-row">
                      <span className="spec-label">Colorway</span>
                      <strong className="spec-value spec-color-pill">
                        <span className="spec-color-dot" style={{ backgroundColor: activeColor.hex }} />
                        {activeColor.name}
                      </strong>
                    </div>
                  )}
                  <div className="spec-row">
                    <span className="spec-label">Foundation Fabric</span>
                    <strong className="spec-value accent">
                      {activeFabric ? activeFabric.name : 'Select a swatch below'}
                    </strong>
                  </div>
                  <div className="spec-row">
                    <span className="spec-label">
                      {selectedProduct.category === 'Sarees' || selectedProduct.category?.includes('Scarfs')
                        ? 'Finish / Drape'
                        : 'Inner Lining'}
                    </span>
                    <strong className="spec-value">{activeLining || 'Standard Finish'}</strong>
                  </div>
                </div>

                {activeMatrix?.colors?.length > 0 && (
                  <div className="color-picker-block">
                    <span className="color-picker-label">Select Colorway</span>
                    <div className="color-swatch-row">
                      {activeMatrix.colors.map((c, idx) => (
                        <button
                          key={idx}
                          type="button"
                          className={`color-swatch-btn ${activeColor?.name === c.name ? 'active' : ''}`}
                          onClick={() => setActiveColor(c)}
                          title={c.name}
                          aria-label={`Select color ${c.name}`}
                        >
                          <span className="color-circle" style={{ backgroundColor: c.hex }} />
                          <span className="color-name">{c.name}</span>
                        </button>
                      ))}
                    </div>
                  </div>
                )}

                <div className="detail-cta-row">
                  <div className="price-display">
                    <span className="price-caption">Bespoke Fitting</span>
                    <span className="price-figure">{formatPrice(activeMatrix?.base_price)}</span>
                  </div>
                  <button
                    type="button"
                    className="maison-primary-btn"
                    onClick={() => handleAddToCart('apparel')}
                  >
                    Add Configured Cut to Bag
                  </button>
                </div>
              </div>
            </div>

            {activeMatrix?.fabrics?.length > 0 && (
              <div className="customization-section">
                <div className="section-heading">
                  <h2>Compatible Foundation Fabrics</h2>
                  <p>Select a material swatch to tailor this silhouette</p>
                </div>
                <div className="fabric-swatch-grid">
                  {activeMatrix.fabrics.map((fabric, idx) => {
                    const isSelected = activeFabric?.name === fabric.name;
                    return (
                      <button
                        key={idx}
                        type="button"
                        className={`floating-swatch-card ${isSelected ? 'selected' : ''}`}
                        onClick={() => setActiveFabric(fabric)}
                      >
                        <div className="swatch-top">
                          <h4>{fabric.name}</h4>
                          {fabric.weight && <span className="weight-pill">{fabric.weight}</span>}
                        </div>
                        <p className="fabric-stat">{fabric.texture}</p>
                        <span className="swatch-action-label">
                          {isSelected ? 'Selected Foundation' : 'Apply to Silhouette'}
                        </span>
                      </button>
                    );
                  })}
                </div>
              </div>
            )}

            {activeMatrix?.lining_options?.length > 0 && (
              <div className="customization-section">
                <div className="section-heading">
                  <h2>
                    {selectedProduct.category === 'Sarees' || selectedProduct.category?.includes('Scarfs')
                      ? 'Drape & Finishing Options'
                      : 'Inner Haberdashery Lining'}
                  </h2>
                  <p>
                    {selectedProduct.category === 'Sarees' || selectedProduct.category?.includes('Scarfs')
                      ? 'Select hand-finishing and accompanying drape details'
                      : 'Choose the interior finish for comfort and drape'}
                  </p>
                </div>
                <div className="lining-selection-row">
                  {activeMatrix.lining_options.map((lining, idx) => (
                    <button
                      key={idx}
                      type="button"
                      className={`floating-lining-pill ${activeLining === lining ? 'active' : ''}`}
                      onClick={() => setActiveLining(lining)}
                    >
                      {lining}
                    </button>
                  ))}
                </div>
              </div>
            )}
          </section>
        ) : shouldShowCollection ? (
          filteredCategory === 'Bespoke Fabrics' ? (
            /* BESPOKE FABRICS VAULT */
            <section className="collection-stage">
              <div className="collection-header">
                <button type="button" className="maison-back-link" onClick={() => handlePageSwitch('atelier')}>
                  Atelier Home
                </button>
                <h1 className="collection-title">Bespoke Fabrics</h1>
                <p className="collection-subtitle">
                  Order raw couture yardage cut to your exact meter requirements.
                </p>
              </div>

              <div className="fabric-vault-grid">
                {fabricProducts.map((product) => {
                  const matrix = parseMatrix(product.customization_matrix);
                  return (
                    <FabricProductCard
                      key={product.base_product_id}
                      product={product}
                      matrix={matrix}
                      isHighlighted={highlightedFabricId === product.base_product_id}
                      onAddToBag={(length) =>
                        handleAddToCart(
                          'fabric_only',
                          {
                            name: product.name,
                            parentCategory: matrix.use_case || 'Bespoke Fabrics',
                            price_per_meter: matrix.price_per_meter || 45
                          },
                          length
                        )
                      }
                    />
                  );
                })}
              </div>
            </section>
          ) : (
            /* ACTIVE DRESS TYPE COLLECTION GALLERY */
            <section className="collection-stage">
              <div className="collection-header">
                <button type="button" className="maison-back-link" onClick={() => handlePageSwitch('atelier')}>
                  Atelier Home
                </button>
                <h1 className="collection-title">
                  {hasSearch && !filteredCategory
                    ? `Results for “${searchQuery}”`
                    : filteredCategory === 'All'
                      ? 'All Collections'
                      : filteredCategory}
                </h1>
                <p className="collection-subtitle">
                  {isCatalogLoading
                    ? 'Preparing atelier pieces...'
                    : `${visibleProducts.length} ${visibleProducts.length === 1 ? 'piece' : 'pieces'} curated`}
                </p>

                {/* Quick floating room switcher */}
                <div className="maison-chapter-index compact">
                  {MENU_CATEGORIES.map((cat) => (
                    <button
                      key={cat.id}
                      type="button"
                      className={`maison-chapter-pill ${filteredCategory === cat.id ? 'active' : ''}`}
                      onClick={() => handleCategoryClick(cat.id)}
                    >
                      <span>{cat.label}</span>
                    </button>
                  ))}
                </div>
              </div>

              {visibleProducts.length === 0 && !isCatalogLoading ? (
                <div className="floating-empty-card">
                  <p>No pieces matched your current filter. Try another dress type or clear your search.</p>
                  <button type="button" className="maison-primary-btn" onClick={() => handlePageSwitch('atelier')}>
                    Return to Atelier Home
                  </button>
                </div>
              ) : (
                <>
                  <div className="catalog-grid-layout">
                    {visibleProducts.slice(0, visibleCount).map((product) => {
                      const cardMatrix = parseMatrix(product.customization_matrix);
                      return (
                        <article
                          key={product.base_product_id}
                          className="floating-catalog-card"
                          onClick={() => {
                            if (product.category === 'Bespoke Fabrics') {
                              setFilteredCategory('Bespoke Fabrics');
                              setHighlightedFabricId(product.base_product_id);
                              setSelectedProductId(null);
                            } else {
                              handleProductSelect(product.base_product_id);
                            }
                          }}
                        >
                          <div className="img-wrapper">
                            <img
                              src={product.image_url || getImagePlaceholder(product.name, product.category)}
                              alt={product.name}
                              loading="lazy"
                              decoding="async"
                            />
                          </div>
                          <div className="card-meta">
                            <div className="card-title-price-row">
                              <h3>{product.name}</h3>
                              <span className="card-price-tag">
                                {product.category === 'Bespoke Fabrics'
                                  ? `${formatPrice(cardMatrix.price_per_meter || cardMatrix.base_price)}/m`
                                  : formatPrice(cardMatrix.base_price)}
                              </span>
                            </div>
                            <span className="category-subtext">{product.category}</span>
                          </div>
                        </article>
                      );
                    })}
                  </div>
                  {visibleProducts.length > visibleCount && (
                    <div className="load-more-wrap">
                      <button
                        type="button"
                        className="maison-float-chip"
                        onClick={() => setVisibleCount((c) => c + 24)}
                      >
                        Show More ({visibleProducts.length - visibleCount} remaining)
                      </button>
                    </div>
                  )}
                </>
              )}
            </section>
          )
        ) : activePage === 'lookbook' ? (
          /* PAGE 2: EDITORIAL LOOKBOOK */
          <section className="lookbook-page">
            <div className="page-intro">
              <h1 className="page-display-title">Seasonal Lookbook</h1>
              <p className="page-display-sub">
                Select any editorial silhouette below to step inside its full collection.
              </p>
            </div>
            <div className="lookbook-editorial-grid">
              {COLLECTION_SHOWCASE.map((col, idx) => (
                <button
                  key={col.id}
                  type="button"
                  className={`lookbook-spread-card ${idx % 3 === 0 ? 'tall' : ''}`}
                  onClick={() => handleCategoryClick(col.id)}
                >
                  <img src={col.image} alt={col.label} loading="lazy" decoding="async" />
                  <div className="spread-overlay">
                    <span className="spread-tag">{col.tagline}</span>
                    <h3>{col.label}</h3>
                  </div>
                </button>
              ))}
            </div>
          </section>
        ) : activePage === 'craft' ? (
          /* PAGE 3: ATELIER CRAFT & HERITAGE */
          <section className="craft-page">
            <div className="page-intro">
              <h1 className="page-display-title">The Craft of Agent Boutique</h1>
              <p className="page-display-sub">
                Every garment begins as raw mill-direct yardage and is tailored to your exact fabric and lining specifications.
              </p>
            </div>

            <div className="craft-pillars-grid">
              <div className="craft-pillar-card">
                <svg className="craft-svg" viewBox="0 0 40 40" fill="none" stroke="currentColor" strokeWidth="1.5">
                  <circle cx="20" cy="20" r="14" />
                  <path d="M12 20h16M20 12v16" strokeLinecap="round" />
                </svg>
                <h3>Architectural Cut</h3>
                <p>Structured shoulders, hand-basted lapels, and fluid evening drapes tailored across 9 signature dress rooms.</p>
              </div>
              <div className="craft-pillar-card">
                <svg className="craft-svg" viewBox="0 0 40 40" fill="none" stroke="currentColor" strokeWidth="1.5">
                  <path d="M8 12h24v16H8z" />
                  <path d="M8 18h24M14 12v16M26 12v16" />
                </svg>
                <h3>Mill-Direct Swatches</h3>
                <p>Mongolian brushed cashmere, mulberry silk, and high-twist wool — available both on garments and by the meter.</p>
              </div>
              <div className="craft-pillar-card">
                <svg className="craft-svg" viewBox="0 0 40 40" fill="none" stroke="currentColor" strokeWidth="1.5">
                  <path d="M20 6l12 8v12l-12 8-12-8V14l12-8z" />
                  <circle cx="20" cy="20" r="4" />
                </svg>
                <h3>Marco Concierge</h3>
                <p>Your private AI stylist pairs silhouettes, fabrics, and linings in real time and sends your order directly to our tailors.</p>
              </div>
            </div>

            <div className="craft-cta-center">
              <button type="button" className="maison-primary-btn" onClick={() => handlePageSwitch('atelier')}>
                Return to Atelier Rooms
              </button>
            </div>
          </section>
        ) : (
          /* PAGE 1: FRAMER-STYLE CINEMATIC ATELIER HOME */
          <div className="framer-atelier-home">
            {/* Full-Bleed Cinematic Hero */}
            <section className="cinematic-hero">
              <img src={HERO_IMAGE} alt="Agent Boutique Couture" className="hero-bg-photo" />
              <div className="hero-vignette" />
              <div className="hero-foreground">
                <div className="hero-copy-block">
                  <span className="hero-season-tag">Autumn / Winter Atelier</span>
                  <h1 className="hero-display-headline">
                    Crafted for presence. Tailored without compromise.
                  </h1>
                  <p className="hero-lead">
                    Nine curated dress rooms, mill-direct fabrics, and private styling by Marco.
                  </p>
                  <div className="hero-action-row">
                    <button
                      type="button"
                      className="maison-primary-btn"
                      onClick={() => roomsRef.current?.scrollIntoView({ behavior: 'smooth' })}
                    >
                      Explore Dress Rooms
                    </button>
                    {!isChatOpen && (
                      <button
                        type="button"
                        className="hero-ghost-btn"
                        onClick={() => setIsChatOpen(true)}
                      >
                        Consult Marco
                      </button>
                    )}
                  </div>
                </div>

                {/* Floating Agent Spotlight Card inside Hero (hides when chat is open) */}
                {!isChatOpen && (
                  <button
                    type="button"
                    className="hero-floating-agent-card"
                    onClick={() => setIsChatOpen(true)}
                  >
                    <div className="hero-agent-emblem">
                      <MarcoCharacter className="hero-agent-crest" mode="dance" />
                    </div>
                    <div className="feature-meta">
                      <span className="feature-kicker">Meet Marco</span>
                      <strong>Let me style your bespoke look</strong>
                      <span className="feature-action">Tap to start styling</span>
                    </div>
                  </button>
                )}
              </div>
            </section>

            {/* Dress Rooms Gallery (only opens collection when clicked!) */}
            <section ref={roomsRef} className="atelier-rooms-section reveal-up">
              <div className="rooms-heading-row">
                <div>
                  <h2>Curated Dress Rooms</h2>
                  <p>Select a category to reveal its complete collection</p>
                </div>
                <button
                  type="button"
                  className="maison-float-chip"
                  onClick={() => handleCategoryClick('All')}
                >
                  View All {catalog.length > 0 ? `(${catalog.length})` : ''}
                </button>
              </div>

              <div className="rooms-bento-grid">
                {COLLECTION_SHOWCASE.map((col, idx) => (
                  <button
                    key={col.id}
                    type="button"
                    className={`room-card reveal-up ${idx === 0 || idx === 3 ? 'wide' : ''}`}
                    onClick={() => handleCategoryClick(col.id)}
                  >
                    <img src={col.image} alt={col.label} loading="lazy" decoding="async" />
                    <div className="room-scrim" />
                    <div className="room-overlay">
                      <div className="room-title-line">
                        <h3>{col.label}</h3>
                        {categoryCounts[col.id] !== undefined && (
                          <span className="room-count">{categoryCounts[col.id]}</span>
                        )}
                      </div>
                      <p>{col.tagline}</p>
                    </div>
                  </button>
                ))}
              </div>
            </section>

            {/* Atelier Craft Strip */}
            <section className="craft-pillars-grid reveal-up">
              <div className="craft-pillar-card">
                <svg className="craft-svg" viewBox="0 0 40 40" fill="none" stroke="currentColor" strokeWidth="1.5">
                  <circle cx="20" cy="20" r="14" />
                  <path d="M12 20h16M20 12v16" strokeLinecap="round" />
                </svg>
                <h3>Bespoke Silhouettes</h3>
                <p>Every suit, gown, coat, and saree can be paired with custom foundation fabrics and linings.</p>
              </div>
              <div className="craft-pillar-card">
                <svg className="craft-svg" viewBox="0 0 40 40" fill="none" stroke="currentColor" strokeWidth="1.5">
                  <path d="M8 12h24v16H8z" />
                  <path d="M8 18h24M14 12v16M26 12v16" />
                </svg>
                <h3>Raw Couture Yardage</h3>
                <p>Order cashmere, silk, and fine wool independently by the meter from our Bespoke Fabrics vault.</p>
              </div>
              <div className="craft-pillar-card">
                <svg className="craft-svg" viewBox="0 0 40 40" fill="none" stroke="currentColor" strokeWidth="1.5">
                  <path d="M20 6l12 8v12l-12 8-12-8V14l12-8z" />
                  <circle cx="20" cy="20" r="4" />
                </svg>
                <h3>Styled by Marco</h3>
                <p>Open the floating stylist anytime to jump directly to matching pieces, swatches, and linings.</p>
              </div>
            </section>
          </div>
        )}
      </main>

      {/* FLOATING MARCO LAUNCHER + CALLOUT WHEN CLOSED */}
      {!isChatOpen && (
        <div className="floating-agent-launcher">
          {!isPromptDismissed && (
            <div className="floating-help-callout" onClick={() => setIsChatOpen(true)}>
              <span className="callout-text">Want some help? Let me style you</span>
              <button
                type="button"
                className="callout-dismiss"
                onClick={(e) => {
                  e.stopPropagation();
                  setIsPromptDismissed(true);
                }}
                aria-label="Dismiss prompt"
              >
                ×
              </button>
            </div>
          )}

          <button
            type="button"
            className="floating-agent-orb"
            onClick={() => setIsChatOpen(true)}
            aria-label="Open Marco personal stylist chat"
          >
            <MarcoCharacter className="orb-crest" mode="dance" />
            <span>Ask Marco</span>
          </button>
        </div>
      )}

      {/* CLASSY FLOATING RIGHT-SIDE CHAT INTERFACE */}
      <aside
        className={`floating-chat-panel ${isChatOpen ? 'open' : ''}`}
        aria-hidden={!isChatOpen}
      >
        <div className="chat-panel-header">
          <div className="chat-persona">
            <div className="persona-emblem">
              <MarcoCharacter className="avatar-crest" mode={isLoading ? 'thinking' : 'idle'} />
            </div>
            <h3>Marco</h3>
          </div>
          <button
            type="button"
            className="chat-close-btn"
            onClick={() => setIsChatOpen(false)}
            aria-label="Close chat"
          >
            ×
          </button>
        </div>

        <div className="chat-quick-prompts">
          {AGENT_QUICK_PROMPTS.map((prompt) => (
            <button
              key={prompt}
              type="button"
              className="chat-prompt-chip"
              onClick={() => sendChatText(prompt)}
              disabled={isLoading}
            >
              {prompt}
            </button>
          ))}
        </div>

        <div className="chat-message-stream">
          {messages.map((msg, index) => (
            <div key={index} className={`message-row ${msg.role}`}>
              <div className="message-bubble">
                <p>{formatAndParseChatText(msg.content)}</p>
              </div>
            </div>
          ))}
          {isLoading && (
            <div className="message-row assistant">
              <div className="message-bubble typing-bubble">
                <MarcoCharacter className="typing-marco-crest" mode="thinking" />
                <span>Marco is curating your look...</span>
              </div>
            </div>
          )}
          <div ref={chatEndRef} />
        </div>

        <form onSubmit={handleSendMessage} className="chat-input-dock">
          <input
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            placeholder="Ask Marco for suits, gowns, fabrics..."
            disabled={isLoading}
          />
          <button type="submit" disabled={isLoading || !input.trim()}>
            Send
          </button>
        </form>
      </aside>

      {/* FLOATING ORDER BAG DRAWER */}
      {isCartOpen && (
        <div className="floating-drawer-backdrop" onClick={() => setIsCartOpen(false)}>
          <div className="floating-cart-drawer" onClick={(e) => e.stopPropagation()}>
            <div className="cart-drawer-header">
              <div>
                <h3>Your Bespoke Bag</h3>
                <span className="cart-subtitle">
                  {totalCartItemsCount} {totalCartItemsCount === 1 ? 'item' : 'items'}
                </span>
              </div>
              <button
                type="button"
                className="chat-close-btn"
                onClick={() => setIsCartOpen(false)}
                aria-label="Close bag"
              >
                ×
              </button>
            </div>

            <div className="cart-items-wrapper-list">
              {cart.length === 0 ? (
                <div className="empty-bag-state">
                  <p>Your bespoke order bag is currently empty.</p>
                </div>
              ) : (
                cart.map((item, idx) => (
                  <div key={idx} className="floating-cart-item">
                    <div className="cart-item-info">
                      {item.type === 'apparel' ? (
                        <>
                          <h4>
                            {item.name} <span className="qty-tag">×{item.quantity}</span>
                          </h4>
                          <span className="category-subtext">{item.category}</span>
                          {item.color && (
                            <p className="cart-spec-note">
                              Color: <span>{item.color}</span>
                            </p>
                          )}
                          <p className="cart-spec-note">
                            Fabric: <span>{item.fabric?.name}</span>
                          </p>
                          <p className="cart-spec-note">
                            Lining: <span>{item.lining}</span>
                          </p>
                        </>
                      ) : (
                        <>
                          <h4>
                            {item.name} <span className="qty-tag">×{item.quantity}</span>
                          </h4>
                          <span className="category-subtext">Independent Material Cut</span>
                          <p className="cart-spec-note">
                            Length: <span>{item.length} Meters</span>
                          </p>
                        </>
                      )}
                    </div>
                    <div className="cart-card-right-actions">
                      <div className="cart-item-price">{item.price}</div>
                      <button
                        type="button"
                        className="cart-remove-btn"
                        onClick={() => handleRemoveFromCart(idx)}
                      >
                        Remove
                      </button>
                    </div>
                  </div>
                ))
              )}
            </div>

            {cart.length > 0 && (
              <div className="cart-drawer-footer">
                <button
                  type="button"
                  className="maison-primary-btn full-width"
                  onClick={handleConfirmOrderSubmit}
                >
                  Confirm Order & Archive
                </button>
              </div>
            )}
          </div>
        </div>
      )}

      {/* SUBTLE FLOATING TOAST */}
      {toast && (
        <div className={`floating-toast ${toast.tone}`}>
          <span>{toast.message}</span>
        </div>
      )}
    </div>
  );
}

function FabricProductCard({ product, matrix, isHighlighted, onAddToBag }) {
  const minLength = matrix.min_cut_length_meters || 1;
  const pricePerMeter = matrix.price_per_meter || 45;
  const [length, setLength] = useState(minLength);
  const cardRef = useRef(null);

  useEffect(() => {
    if (isHighlighted && cardRef.current) {
      cardRef.current.scrollIntoView({ behavior: 'smooth', block: 'center' });
    }
  }, [isHighlighted]);

  return (
    <article ref={cardRef} className={`floating-fabric-card ${isHighlighted ? 'highlighted' : ''}`}>
      {product.image_url && (
        <div className="fabric-img-wrap">
          <img
            src={product.image_url}
            alt={product.name}
            className="fabric-product-img"
            loading="lazy"
            decoding="async"
          />
        </div>
      )}
      <div className="fabric-card-body">
        <div className="fabric-card-header">
          <div>
            <h4>{product.name}</h4>
            <span className="fabric-use-case">{matrix.use_case || 'Premium Bespoke Fabric'}</span>
          </div>
          {matrix.weight_gsm && <span className="weight-pill">{matrix.weight_gsm}</span>}
        </div>
        {matrix.weave_texture && <p className="fabric-stat">{matrix.weave_texture}</p>}
        <div className="fabric-length-row">
          <label>Cut Length</label>
          <div className="input-stepper-flex">
            <input
              type="number"
              min={minLength}
              max="50"
              value={length}
              onChange={(e) => setLength(Math.max(minLength, parseInt(e.target.value, 10) || minLength))}
            />
            <span>m</span>
          </div>
        </div>
        <button
          type="button"
          className="maison-primary-btn full-width"
          onClick={() => onAddToBag(length)}
        >
          Add Fabric (${(length * pricePerMeter).toFixed(2)})
        </button>
      </div>
    </article>
  );
}

export default App;
