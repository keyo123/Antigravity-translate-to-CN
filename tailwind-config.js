/**
 * Tailwind CSS Play CDN configuration for the Jetbox dev server.
 * This mirrors the theme from jetskiMain.scss so that Tailwind utility
 * classes resolve to the same values as in production.
 */
window['tailwind'] = window['tailwind'] || {};
window['tailwind']['config'] = {
  theme: {
    extend: {
      keyframes: {
        'fade-in': {
          '0%': {opacity: '0'},
          '100%': {opacity: '1'},
        },
        'unread-ping': {
          '0%': {transform: 'scale(0.375)', opacity: '0.5'},
          '50%': {transform: 'scale(1.25)', opacity: '0'},
          '100%': {transform: 'scale(0.375)', opacity: '0'},
        },
      },
      animation: {
        'fade-in': 'fade-in 0.2s ease-in-out',
        'unread-ping': 'unread-ping 4s cubic-bezier(0.22, 1, 0.36, 1) infinite',
      },
      colors: {
        red: {
          DEFAULT: '#cb3d3d',
          50: '#fdf3f3',
          100: '#fbe5e5',
          200: '#f9cfcf',
          300: '#f3aeae',
          400: '#ea7f7f',
          500: '#de5555',
          600: '#cb3d3d',
          700: '#a92c2c',
          800: '#8c2828',
          900: '#752727',
        },
        orange: {
          DEFAULT: '#e8975f',
          50: '#fdf6ef',
          100: '#faebda',
          200: '#f5d3b3',
          300: '#eeb683',
          400: '#e8975f',
          500: '#e0712f',
          600: '#d25924',
          700: '#ae4320',
          800: '#8b3721',
          900: '#70301e',
        },
        gold: {
          DEFAULT: '#cab43e',
          50: '#faf9ec',
          100: '#f2f1cf',
          200: '#e6e1a2',
          300: '#d8cc6c',
          400: '#cab43e',
          500: '#bca136',
          600: '#a2812c',
          700: '#826026',
          800: '#6d4f26',
          900: '#5e4225',
        },
        green: {
          DEFAULT: '#7aae66',
          50: '#f6f9f4',
          100: '#e9f3e5',
          200: '#d4e6cc',
          300: '#b0d2a3',
          400: '#7aae66',
          500: '#63984f',
          600: '#4e7c3d',
          700: '#406233',
          800: '#354f2c',
          900: '#2c4225',
        },
        blue: {
          DEFAULT: '#6a9fcb',
          50: '#f4f7fb',
          100: '#e7eff7',
          200: '#cadced',
          300: '#9cbedd',
          400: '#6a9fcb',
          500: '#4380b4',
          600: '#316698',
          700: '#29527b',
          800: '#254667',
          900: '#243d56',
        },
        violet: {
          DEFAULT: '#bb84cc',
          50: '#fbf8fc',
          100: '#f6eef9',
          200: '#efe0f4',
          300: '#e2c8ea',
          400: '#cea5db',
          500: '#bb84cc',
          600: '#a665b8',
          700: '#8f519f',
          800: '#764683',
          900: '#60396a',
        },
        surface: {
          DEFAULT: '#1d1f21',
          50: '#f6f6f7',
          100: '#e1e4e6',
          200: '#c3c8cc',
          300: '#9da5ab',
          400: '#788189',
          500: '#5d676f',
          600: '#495158',
          700: '#3d4348',
          800: '#33383c',
          900: '#1d1f21',
        },
        'tag-orange': '#D28D3F',
        'foreground': 'var(--foreground)',
        'border': 'var(--border)',
        'editor-background': 'var(--vscode-editor-background)',
        'generic-gray': 'var(--vscode-commandCenter-inactiveBorder)',
        'primary': 'var(--primary)',
        'primary-hover': 'var(--vscode-button-hoverBackground)',
        'primary-foreground': 'var(--primary-foreground)',
        'secondary': 'var(--secondary)',
        'secondary-hover': 'var(--vscode-button-secondaryHoverBackground)',
        'secondary-foreground': 'var(--secondary-foreground)',
        'sidebar': 'var(--sidebar)',
        'notifications-background': 'var(--vscode-notifications-background)',
        'notifications-foreground': 'var(--vscode-notifications-foreground)',
        'notifications-border': 'var(--vscode-notifications-border)',
        'notifications-icon': 'var(--vscode-notificationsInfoIcon-foreground)',
        'outline-color': 'var(--vscode-contrastBorder)',
        'outline-focus-color': 'var(--vscode-list-focusOutline)',
        'link-color': 'var(--vscode-textLink-foreground)',
        'sideBar-background': 'var(--vscode-sideBar-background)',
        'warning': 'var(--vscode-editorWarning-foreground)',
        'error-color': 'var(--vscode-errorForeground)',
        'dnd-overlay': 'var(--vscode-editorGroup-dropBackground)',
        'list-hover': 'var(--vscode-list-hoverBackground)',
        'list-hover-subtle': 'var(--vscode-list-hoverBackground-subtle)',
        'stark-background': 'var(--vscode-starkButton-background)',
        'stark-foreground': 'var(--vscode-starkButton-foreground)',
        'stark-hover-background': 'var(--vscode-starkButton-hoverBackground)',
        'code-foreground': 'var(--vscode-textPreformat-foreground)',
        'code-background': 'var(--vscode-textPreformat-background)',
        'input-background': 'var(--vscode-input-background)',
        'input-foreground': 'var(--vscode-input-foreground)',
        'input-border': 'var(--vscode-input-border)',
        'input-placeholder': 'var(--vscode-input-placeholderForeground)',
        'keybindingLabel-background':
            'var(--vscode-keybindingLabel-background)',
        'quickinput-background': 'var(--vscode-quickInput-background)',
        'quickinput-foreground': 'var(--vscode-quickInput-foreground)',
        'focus-border': 'var(--vscode-focusBorder)',
        'list-active-selection': 'var(--vscode-list-activeSelectionBackground)',
        'ide-active-selection-background':
            'var(--vscode-list-activeSelectionBackground)',
        'list-inactive-selection':
            'var(--vscode-list-inactiveSelectionBackground)',
        'quickinput-list-focusBackground':
            'var(--vscode-quickInputList-focusBackground)',
        'quickinput-list-focusForeground':
            'var(--vscode-quickInputList-focusForeground)',
        'quickinputTitle-background':
            'var(--vscode-quickInputTitle-background)',
        'quickInputList-focusIconForeground':
            'var(--vscode-quickInputList-focusIconForeground)',
        'radio-inactiveHoverBackground':
            'var(--vscode-radio-inactiveHoverBackground)',
        'menu-focusForeground': 'var(--vscode-menu-focusForeground)',
        'editorWidget-background': 'var(--vscode-editorWidget-background)',
        'editorLineNumber-foreground':
            'var(--vscode-editorLineNumber-foreground)',
        'ide-button-hover-background': 'var(--vscode-button-hoverBackground)',
        'ide-button-background': 'var(--vscode-button-background)',
        'ide-button-color': 'var(--vscode-button-foreground)',
        'ide-chat-background': 'var(--vscode-sideBar-background)',
        'ide-editor-background': 'var(--vscode-editor-background)',
        'ide-task-section-background': 'var(--ide-task-section-background)',
        'ide-button-secondary-hover-background':
            'var(--vscode-button-secondaryHoverBackground)',
        'ide-button-secondary-background':
            'var(--vscode-button-secondaryBackground)',
        'ide-button-secondary-color':
            'var(--vscode-button-secondaryForeground)',
        'sash-hover': 'var(--vscode-sash-hoverBorder)',
        'ide-active-selection-color': 'var(--codeium-active-selection-color)',
        'agent-convo-background': 'var(--vscode-editor-background)',
        'list-highlight-foreground': 'var(--vscode-list-highlightForeground)',
        'selection-background': 'var(--vscode-editor-selectionBackground)',
        'toolbar-hover-background': 'var(--vscode-toolbar-hoverBackground)',
        'tab-active-foreground': 'var(--vscode-tab-activeForeground)',
        'tab-inactive-foreground': 'var(--vscode-tab-inactiveForeground)',
        'gitDecoration-modifiedResourceForeground':
            'var(--vscode-gitDecoration-modifiedResourceForeground)',
        'gitDecoration-addedResourceForeground':
            'var(--vscode-gitDecoration-addedResourceForeground)',
        'gitDecoration-deletedResourceForeground':
            'var(--vscode-gitDecoration-deletedResourceForeground)',
        'gitDecoration-untrackedResourceForeground':
            'var(--vscode-gitDecoration-untrackedResourceForeground)',
        'gitDecoration-renamedResourceForeground':
            'var(--vscode-gitDecoration-renamedResourceForeground)',
        'gitDecoration-ignoredResourceForeground':
            'var(--vscode-gitDecoration-ignoredResourceForeground)',
        'gitDecoration-stageModifiedResourceForeground':
            'var(--vscode-gitDecoration-stageModifiedResourceForeground)',
        'gitDecoration-stageDeletedResourceForeground':
            'var(--vscode-gitDecoration-stageDeletedResourceForeground)',
        'gitDecoration-conflictingResourceForeground':
            'var(--vscode-gitDecoration-conflictingResourceForeground)',
        'gitDecoration-submoduleResourceForeground':
            'var(--vscode-gitDecoration-submoduleResourceForeground)',
        'diffEditor-insertedLineBackground':
            'var(--vscode-diffEditor-insertedLineBackground)',
        'diffEditor-removedLineBackground':
            'var(--vscode-diffEditor-removedLineBackground)',
        'diffEditor-insertedTextBackground':
            'var(--vscode-diffEditor-insertedTextBackground)',
        'diffEditor-removedTextBackground':
            'var(--vscode-diffEditor-removedTextBackground)',
        'checkbox-background': 'var(--vscode-checkbox-background)',
        'checkbox-foreground': 'var(--vscode-checkbox-foreground)',
        'checkbox-border': 'var(--vscode-checkbox-border)',
        'banner-background': 'var(--vscode-banner-background)',
        'banner-foreground': 'var(--vscode-banner-foreground)',
        'editor-findMatch': 'var(--vscode-editor-findMatchBackground)',
        'editor-findMatchHighlight':
            'var(--vscode-editor-findMatchHighlightBackground)',
        'editor-findMatchBorder': 'var(--vscode-editor-findMatchBorder)',
      },
      fontSize: {
        'xs': ['0.75rem'],
        'sm': ['0.875rem'],
        'base': ['1rem'],
        'lg': ['1.125rem'],
        'xl': ['1.25rem'],
        '2xl': ['1.5rem'],
      },
    },
  },
  corePlugins: {
    preflight: true,
  },
};
