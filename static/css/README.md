# CSS System - โฮงเกือหมา ม.อุบล

## โครงสร้างไฟล์ CSS

### ไฟล์หลัก
- **`main.css`** - ไฟล์หลักที่รวม CSS ทั้งหมดเข้าด้วยกัน
- **`style.css`** - CSS พื้นฐานและตัวแปร
- **`common-ui.css`** - UI components ที่ใช้ร่วมกัน
- **`layout.css`** - การจัดวาง layout และ navigation
- **`navigation.css`** - การนำทางและเมนู
- **`pages.css`** - สไตล์สำหรับหน้าเฉพาะ
- **`components.css`** - Components พิเศษ
- **`forms.css`** - ฟอร์มและอินพุต
- **`tables.css`** - ตารางและการแสดงข้อมูล
- **`modals.css`** - โมดอลและโอเวอร์เลย์
- **`typography.css`** - ตัวอักษรและไอคอน
- **`media.css`** - สื่อและรูปภาพ
- **`accessibility.css`** - การเข้าถึง
- **`animations.css`** - การเคลื่อนไหวและ transitions
- **`themes.css`** - ธีมและสี
- **`utilities.css`** - เครื่องมือและตัวช่วย
- **`breakpoints.css`** - จุดแตกหักและ media queries
- **`responsive.css`** - การออกแบบที่ตอบสนอง
- **`performance.css`** - การปรับปรุงประสิทธิภาพ
- **`print.css`** - สไตล์สำหรับการพิมพ์
- **`dark-mode.css`** - โหมดมืด (สำหรับอนาคต)

## การใช้งาน

### 1. การ import CSS
```html
<!-- ในไฟล์ HTML -->
<link href="{{ url_for('static', filename='css/main.css') }}" rel="stylesheet">
```

### 2. CSS Variables
```css
:root {
    --primary-blue: #03418a;
    --secondary-orange: #ffc107;
    --text-primary: #052c65;
    --bg-primary: #d8e6f8;
    /* และอื่นๆ */
}
```

### 3. Utility Classes
```html
<!-- Spacing -->
<div class="m-3 p-4">Content</div>

<!-- Colors -->
<span class="text-primary bg-light">Text</span>

<!-- Display -->
<div class="d-flex justify-content-center">Flex content</div>
```

## Components

### 1. Buttons
```html
<button class="btn btn-primary">Primary Button</button>
<button class="btn btn-secondary">Secondary Button</button>
<button class="btn btn-outline-primary">Outline Button</button>
```

### 2. Cards
```html
<div class="card">
    <div class="card-header">Header</div>
    <div class="card-body">Body content</div>
    <div class="card-footer">Footer</div>
</div>
```

### 3. Forms
```html
<!-- Basic form -->
<div class="form-group">
    <label class="form-label">Label</label>
    <input type="text" class="form-control" placeholder="Input">
</div>

<!-- Form with validation -->
<div class="form-group">
    <label class="form-label required">Required Field</label>
    <input type="text" class="form-control is-invalid">
    <div class="invalid-feedback">This field is required</div>
</div>

<!-- Checkbox and Radio -->
<div class="form-check">
    <input class="form-check-input" type="checkbox" id="checkbox1">
    <label class="form-check-label" for="checkbox1">Checkbox</label>
</div>

<div class="form-check">
    <input class="form-check-input" type="radio" id="radio1" name="radio">
    <label class="form-check-label" for="radio1">Radio</label>
</div>

<!-- File upload -->
<div class="file-upload-area">
    <div class="file-upload-icon">📁</div>
    <div class="file-upload-text">Drag and drop files here</div>
    <div class="file-upload-hint">or click to select files</div>
</div>

<!-- Form actions -->
<div class="form-actions">
    <button type="button" class="btn btn-secondary">Cancel</button>
    <button type="submit" class="btn btn-primary">Submit</button>
</div>
```

### 4. Tables
```html
<!-- Basic table -->
<div class="table-container">
    <div class="table-header">
        <h3>Table Title</h3>
    </div>
    <table class="table table-striped table-hover">
        <thead>
            <tr>
                <th>Header 1</th>
                <th>Header 2</th>
                <th>Actions</th>
            </tr>
        </thead>
        <tbody>
            <tr>
                <td>Data 1</td>
                <td>Data 2</td>
                <td class="table-cell-actions">
                    <button class="btn btn-sm btn-primary">Edit</button>
                    <button class="btn btn-sm btn-danger">Delete</button>
                </td>
            </tr>
        </tbody>
    </table>
</div>

<!-- Table with filters -->
<div class="table-container">
    <div class="table-filters">
        <div class="table-search">
            <input type="text" class="form-control" placeholder="Search...">
            <i class="fas fa-search search-icon"></i>
        </div>
        <select class="form-select">
            <option>All Status</option>
            <option>Active</option>
            <option>Inactive</option>
        </select>
    </div>
    <table class="table table-sortable">
        <thead>
            <tr>
                <th class="sort-none">Name</th>
                <th class="sort-none">Status</th>
                <th class="sort-none">Date</th>
            </tr>
        </thead>
        <tbody>
            <tr>
                <td>John Doe</td>
                <td><span class="table-cell-status active">Active</span></td>
                <td>2024-01-01</td>
            </tr>
        </tbody>
    </table>
</div>

<!-- Empty state -->
<div class="table-empty">
    <div class="table-empty-icon">📊</div>
    <div class="table-empty-text">No data available</div>
    <div class="table-empty-subtext">Try adjusting your filters or add new data</div>
</div>
```

### 5. Modals and Overlays
```html
<!-- Basic modal -->
<div class="modal-overlay">
    <div class="modal-content">
        <div class="modal-header">
            <h3 class="modal-title">Modal Title</h3>
            <button class="modal-close">&times;</button>
        </div>
        <div class="modal-body">
            <p>Modal content goes here</p>
        </div>
        <div class="modal-footer">
            <button class="btn btn-secondary">Cancel</button>
            <button class="btn btn-primary">Save</button>
        </div>
    </div>
</div>

<!-- Confirmation modal -->
<div class="modal-overlay modal-confirm">
    <div class="modal-content">
        <div class="modal-body">
            <div class="modal-confirm-icon">⚠️</div>
            <div class="modal-confirm-text">Are you sure?</div>
            <div class="modal-confirm-subtext">This action cannot be undone</div>
        </div>
        <div class="modal-footer">
            <button class="btn btn-secondary">Cancel</button>
            <button class="btn btn-danger">Delete</button>
        </div>
    </div>
</div>

<!-- Toast notification -->
<div class="toast-container">
    <div class="toast success">
        <div class="toast-header">
            <div class="toast-title">Success</div>
            <button class="toast-close">&times;</button>
        </div>
        <div class="toast-body">Operation completed successfully</div>
        <div class="toast-progress"></div>
    </div>
</div>

<!-- Tooltip -->
<div class="tooltip">
    <span>Hover me</span>
    <div class="tooltip-text">This is a tooltip</div>
</div>

<!-- Popover -->
<div class="popover">
    <button class="btn btn-primary">Click me</button>
    <div class="popover-content">
        <div class="popover-title">Popover Title</div>
        <div class="popover-body">This is popover content</div>
    </div>
</div>
```

### 6. Alerts
```html
<div class="alert alert-success">Success message</div>
<div class="alert alert-danger">Error message</div>
<div class="alert alert-warning">Warning message</div>
<div class="alert alert-info">Info message</div>
```

### 7. Typography and Icons
```html
<!-- Headings -->
<h1>Heading 1</h1>
<h2>Heading 2</h2>
<h3>Heading 3</h3>

<!-- Text sizes -->
<p class="text-xs">Extra small text</p>
<p class="text-sm">Small text</p>
<p class="text-base">Base text</p>
<p class="text-lg">Large text</p>
<p class="text-xl">Extra large text</p>

<!-- Text weights -->
<p class="font-light">Light weight</p>
<p class="font-normal">Normal weight</p>
<p class="font-medium">Medium weight</p>
<p class="font-semibold">Semibold weight</p>
<p class="font-bold">Bold weight</p>

<!-- Text colors -->
<p class="text-primary">Primary color</p>
<p class="text-success">Success color</p>
<p class="text-warning">Warning color</p>
<p class="text-danger">Danger color</p>

<!-- Icons -->
<i class="fas fa-home icon-primary"></i>
<i class="fas fa-user icon-success"></i>
<i class="fas fa-settings icon-warning"></i>

<!-- Icon buttons -->
<button class="btn-icon">
    <i class="fas fa-plus"></i>
</button>

<!-- Icon with text -->
<div class="icon-text">
    <i class="fas fa-envelope icon-primary"></i>
    <span>Email us</span>
</div>

<!-- Icon list -->
<ul class="icon-list">
    <li>
        <i class="fas fa-check icon-success"></i>
        <span>Feature 1</span>
    </li>
    <li>
        <i class="fas fa-check icon-success"></i>
        <span>Feature 2</span>
    </li>
</ul>
```

### 8. Media and Images
```html
<!-- Basic images -->
<img src="image.jpg" alt="Image" class="img-fluid">
<img src="avatar.jpg" alt="Avatar" class="avatar avatar-lg">
<img src="logo.png" alt="Logo" class="logo logo-lg">

<!-- Image sizes -->
<img src="image.jpg" alt="Small" class="img-sm">
<img src="image.jpg" alt="Medium" class="img-md">
<img src="image.jpg" alt="Large" class="img-lg">

<!-- Image aspect ratios -->
<img src="image.jpg" alt="16:9" class="img-16x9">
<img src="image.jpg" alt="4:3" class="img-4x3">
<img src="image.jpg" alt="1:1" class="img-1x1">

<!-- Image gallery -->
<div class="image-gallery">
    <div class="gallery-item">
        <img src="image1.jpg" alt="Image 1">
        <div class="gallery-overlay">
            <div class="gallery-caption">
                <div class="gallery-title">Image 1</div>
                <div class="gallery-description">Description</div>
            </div>
        </div>
    </div>
    <div class="gallery-item">
        <img src="image2.jpg" alt="Image 2">
        <div class="gallery-overlay">
            <div class="gallery-caption">
                <div class="gallery-title">Image 2</div>
                <div class="gallery-description">Description</div>
            </div>
        </div>
    </div>
</div>

<!-- Image carousel -->
<div class="image-carousel">
    <div class="carousel-container">
        <div class="carousel-item">
            <img src="slide1.jpg" alt="Slide 1">
        </div>
        <div class="carousel-item">
            <img src="slide2.jpg" alt="Slide 2">
        </div>
    </div>
    <button class="carousel-controls prev">‹</button>
    <button class="carousel-controls next">›</button>
    <div class="carousel-indicators">
        <button class="carousel-indicator active"></button>
        <button class="carousel-indicator"></button>
    </div>
</div>

<!-- Video -->
<div class="video-responsive">
    <iframe src="https://www.youtube.com/embed/VIDEO_ID" allowfullscreen></iframe>
</div>

<!-- Audio player -->
<div class="audio-player">
    <audio controls>
        <source src="audio.mp3" type="audio/mpeg">
    </audio>
    <div class="audio-controls">
        <button class="audio-play-btn">▶</button>
        <div class="audio-progress">
            <div class="audio-progress-bar"></div>
        </div>
        <div class="audio-time">0:00 / 3:45</div>
    </div>
</div>

<!-- File preview -->
<div class="file-preview">
    <div class="file-preview-item">
        <img src="preview.jpg" alt="Preview">
        <button class="file-preview-remove">×</button>
    </div>
    <div class="file-preview-item">
        <div class="file-icon">📄</div>
        <button class="file-preview-remove">×</button>
    </div>
</div>

<!-- Avatar group -->
<div class="avatar-group">
    <img src="avatar1.jpg" alt="User 1" class="avatar">
    <img src="avatar2.jpg" alt="User 2" class="avatar">
    <img src="avatar3.jpg" alt="User 3" class="avatar">
    <div class="avatar avatar-more">+5</div>
</div>
```

### 9. Accessibility
```html
<!-- Skip links -->
<a href="#main-content" class="skip-link">Skip to main content</a>

<!-- Screen reader only content -->
<span class="sr-only">Screen reader only text</span>

<!-- ARIA labels -->
<button aria-label="Close dialog">×</button>
<div aria-label="User status: Online" class="status-indicator online"></div>

<!-- Live regions -->
<div class="live-region" aria-live="polite" aria-atomic="true">
    Status updates will appear here
</div>

<!-- Form validation -->
<input type="email" required aria-invalid="false" aria-describedby="email-error">
<div id="email-error" class="error-message" role="alert">
    Please enter a valid email address
</div>

<!-- Progress indicators -->
<div class="progress-container" role="progressbar" aria-valuenow="75" aria-valuemin="0" aria-valuemax="100">
    <div class="progress-bar" style="width: 75%"></div>
</div>

<!-- Table sorting -->
<table>
    <thead>
        <tr>
            <th aria-sort="ascending">Name</th>
            <th aria-sort="none">Date</th>
        </tr>
    </thead>
</table>

<!-- Modal accessibility -->
<div class="modal-overlay" aria-hidden="false" role="dialog" aria-labelledby="modal-title">
    <div class="modal-content">
        <h3 id="modal-title">Modal Title</h3>
        <!-- Modal content -->
    </div>
</div>

<!-- Toast notifications -->
<div class="toast success" role="alert" aria-live="assertive">
    <div class="toast-title">Success</div>
    <div class="toast-body">Operation completed successfully</div>
</div>
```

### 10. Badges
```html
<span class="badge badge-primary">Primary</span>
<span class="badge badge-success">Success</span>
<span class="badge badge-warning">Warning</span>
<span class="badge badge-danger">Danger</span>
```

## Layout Components

### 1. Header
```html
<header class="header">
    <div class="header-content">
        <a href="/" class="logo">Logo</a>
        <nav class="nav">
            <a href="/" class="nav-link">Home</a>
            <a href="/about" class="nav-link">About</a>
        </nav>
    </div>
</header>
```

### 2. Navigation
```html
<!-- Main navbar -->
<nav class="navbar">
    <div class="navbar-brand">
        <img src="logo.png" alt="Logo">
        <span>Brand Name</span>
    </div>
    <ul class="navbar-nav">
        <li class="nav-item">
            <a href="/" class="nav-link active">
                <i class="fas fa-home"></i>
                <span>Home</span>
            </a>
        </li>
        <li class="nav-item dropdown">
            <button class="dropdown-toggle">
                <i class="fas fa-user"></i>
                <span>User</span>
            </button>
            <div class="dropdown-menu">
                <a href="/profile" class="dropdown-item">Profile</a>
                <a href="/settings" class="dropdown-item">Settings</a>
                <div class="dropdown-divider"></div>
                <a href="/logout" class="dropdown-item">Logout</a>
            </div>
        </li>
    </ul>
    <div class="user-menu">
        <img src="avatar.jpg" alt="User" class="user-avatar">
        <div class="user-info">
            <div class="user-name">John Doe</div>
            <div class="user-role">Admin</div>
        </div>
    </div>
</nav>

<!-- Sidebar -->
<aside class="sidebar">
    <div class="sidebar-header">
        <h4 class="sidebar-logo">
            <img src="logo.png" alt="Logo">
            <span>Dashboard</span>
        </h4>
    </div>
    <ul class="sidebar-nav">
        <li class="sidebar-nav-item">
            <a href="/dashboard" class="sidebar-nav-link active">
                <i class="fas fa-home sidebar-nav-icon"></i>
                <span class="sidebar-nav-text">Dashboard</span>
                <span class="sidebar-nav-badge">5</span>
            </a>
        </li>
        <li class="sidebar-nav-item">
            <a href="/users" class="sidebar-nav-link">
                <i class="fas fa-users sidebar-nav-icon"></i>
                <span class="sidebar-nav-text">Users</span>
            </a>
        </li>
    </ul>
</aside>

<!-- Breadcrumb -->
<nav class="breadcrumb">
    <li class="breadcrumb-item">
        <a href="/" class="breadcrumb-link">Home</a>
    </li>
    <li class="breadcrumb-item">
        <a href="/dashboard" class="breadcrumb-link">Dashboard</a>
    </li>
    <li class="breadcrumb-item active">Current Page</li>
</nav>

<!-- Tabs -->
<div class="tab-nav">
    <div class="tab-nav-item">
        <a href="#tab1" class="tab-nav-link active">Tab 1</a>
    </div>
    <div class="tab-nav-item">
        <a href="#tab2" class="tab-nav-link">Tab 2</a>
    </div>
</div>

<!-- Steps -->
<div class="step-nav">
    <div class="step-item completed">
        <div class="step-circle">1</div>
        <div class="step-label">Step 1</div>
    </div>
    <div class="step-item active">
        <div class="step-circle">2</div>
        <div class="step-label">Step 2</div>
    </div>
    <div class="step-item">
        <div class="step-circle">3</div>
        <div class="step-label">Step 3</div>
    </div>
</div>
```

### 3. Main Content
```html
<main class="main-content">
    <div class="content-header">
        <h1 class="content-title">Page Title</h1>
        <p class="content-subtitle">Page subtitle</p>
    </div>
    <div class="content-body">
        <!-- Page content -->
    </div>
</main>
```

## Page-specific Styles

### 1. Home Page
```html
<section class="hero-section">
    <h1 class="hero-title">Welcome</h1>
    <p class="hero-subtitle">Subtitle</p>
</section>

<div class="feature-card">
    <div class="feature-icon">📱</div>
    <h3>Feature Title</h3>
    <p>Feature description</p>
</div>
```

### 2. Dashboard
```html
<div class="dashboard-stats">
    <div class="stat-card">
        <div class="stat-number">123</div>
        <div class="stat-label">Total Users</div>
    </div>
</div>
```

### 3. Dog Cards
```html
<div class="dog-grid">
    <div class="dog-card">
        <img src="dog.jpg" alt="Dog" class="dog-image">
        <div class="dog-info">
            <h3 class="dog-name">Dog Name</h3>
            <p class="dog-details">Details</p>
            <p class="dog-description">Description</p>
        </div>
    </div>
</div>
```

## Special Components

### 1. Image Gallery
```html
<div class="image-gallery">
    <div class="gallery-item">
        <img src="image.jpg" alt="Image">
        <div class="gallery-overlay">Overlay text</div>
    </div>
</div>
```

### 2. Progress Bar
```html
<div class="progress-container">
    <div class="progress-bar" style="width: 75%"></div>
</div>
```

### 3. Tabs
```html
<div class="tab-container">
    <div class="tab-nav">
        <button class="tab-nav-item active">Tab 1</button>
        <button class="tab-nav-item">Tab 2</button>
    </div>
    <div class="tab-content active">Content 1</div>
    <div class="tab-content">Content 2</div>
</div>
```

### 4. Accordion
```html
<div class="accordion">
    <div class="accordion-item">
        <div class="accordion-header">
            <span>Header</span>
            <i class="fas fa-chevron-down accordion-icon"></i>
        </div>
        <div class="accordion-content">Content</div>
    </div>
</div>
```

## Responsive Design

### Breakpoints
- **Extra Small**: < 576px
- **Small**: 576px - 767px
- **Medium**: 768px - 991px
- **Large**: 992px - 1199px
- **Extra Large**: ≥ 1200px

### Responsive Classes
```html
<!-- Display -->
<div class="d-none d-md-block">Hidden on mobile</div>
<div class="d-block d-md-none">Only on mobile</div>

<!-- Spacing -->
<div class="p-2 p-md-4">Responsive padding</div>

<!-- Grid -->
<div class="col-12 col-md-6 col-lg-4">Responsive column</div>
```

## Accessibility

### 1. Focus Management
- ทุก interactive elements มี focus styles
- Keyboard navigation support
- Screen reader friendly

### 2. Color Contrast
- สีมีความคมชัดเพียงพอ
- รองรับ high contrast mode
- ไม่พึ่งพาเฉพาะสีในการสื่อสาร

### 3. Motion
- รองรับ prefers-reduced-motion
- Animation ที่เหมาะสม
- ไม่ทำให้เกิดอาการวิงเวียน

## Browser Support

- **Chrome**: 90+
- **Firefox**: 88+
- **Safari**: 14+
- **Edge**: 90+
- **Mobile browsers**: Latest versions

## Performance

### 1. CSS Optimization
- ใช้ CSS variables สำหรับการจัดการสี
- Minimal CSS footprint
- Efficient selectors

### 2. Loading Strategy
- Critical CSS inline
- Non-critical CSS async loading
- Font loading optimization

## การบำรุงรักษา

### 1. การเพิ่มสไตล์ใหม่
1. ตรวจสอบว่ามี utility class ที่ใช้ได้แล้วหรือไม่
2. ถ้าไม่มี ให้เพิ่มในไฟล์ที่เหมาะสม
3. ใช้ CSS variables สำหรับค่าที่อาจเปลี่ยนแปลง

### 2. การแก้ไขปัญหา
1. ตรวจสอบ CSS specificity
2. ใช้ browser dev tools
3. ตรวจสอบ responsive behavior

### 3. การอัปเดต
1. ทดสอบในหลาย browser
2. ตรวจสอบ accessibility
3. ทดสอบ performance impact

## Special Features

### 1. Animations
```html
<!-- Fade animations -->
<div class="animate-fade-in">Fade in content</div>
<div class="animate-fade-out">Fade out content</div>

<!-- Slide animations -->
<div class="animate-slide-in-up">Slide in from bottom</div>
<div class="animate-slide-in-down">Slide in from top</div>

<!-- Scale animations -->
<div class="animate-scale-in">Scale in content</div>
<div class="animate-bounce-in">Bounce in content</div>

<!-- Hover animations -->
<div class="hover-scale">Hover to scale</div>
<div class="hover-glow">Hover to glow</div>
```

### 2. Themes
```html
<!-- Theme switcher -->
<div class="theme-switcher">
    <button class="theme-default active"></button>
    <button class="theme-blue"></button>
    <button class="theme-green"></button>
    <button class="theme-purple"></button>
</div>

<!-- Apply theme to body -->
<body class="theme-blue">
    <!-- Content with blue theme -->
</body>
```

### 3. Utilities
```html
<!-- Spacing -->
<div class="m-3 p-4">Margin and padding</div>

<!-- Display -->
<div class="d-flex justify-content-center">Flexbox</div>

<!-- Colors -->
<span class="text-primary bg-light">Colored text</span>

<!-- Borders -->
<div class="border border-primary rounded">Bordered content</div>

<!-- Shadows -->
<div class="shadow-lg">Large shadow</div>
```

### 4. Print Styles
```html
<!-- Print-only content -->
<div class="print-only">Only visible when printing</div>

<!-- Hide from print -->
<div class="no-print">Hidden when printing</div>

<!-- Page breaks -->
<div class="page-break-before">New page before</div>
<div class="page-break-after">New page after</div>
```

### 5. Performance
```html
<!-- Optimized images -->
<img src="image.jpg" alt="Image" class="img-optimized" loading="lazy">

<!-- Critical content -->
<div class="critical-content">Above the fold content</div>

<!-- Non-critical content -->
<div class="non-critical-content">Below the fold content</div>

<!-- Performance indicators -->
<div class="performance-indicator">
    <div class="loading-spinner"></div>
    <div class="loading-text">Loading...</div>
</div>

<!-- Optimized animations -->
<div class="animate-optimized">Optimized animation</div>

<!-- Resource hints -->
<link rel="preload" href="critical.css" as="style">
<link rel="prefetch" href="non-critical.css" as="style">
```

### 6. Responsive Design
```html
<!-- Responsive display -->
<div class="d-none d-md-block">Hidden on mobile</div>
<div class="d-block d-md-none">Only on mobile</div>

<!-- Responsive spacing -->
<div class="p-2 p-md-4">Responsive padding</div>

<!-- Responsive grid -->
<div class="col-12 col-md-6 col-lg-4">Responsive column</div>
```

## Best Practices

1. **ใช้ semantic HTML** - ใช้ HTML elements ที่เหมาะสม
2. **Mobile First** - เริ่มจาก mobile แล้วขยายไป desktop
3. **Consistent Spacing** - ใช้ spacing scale ที่สม่ำเสมอ
4. **Meaningful Names** - ใช้ชื่อ class ที่สื่อความหมาย
5. **Performance** - หลีกเลี่ยง CSS ที่ซับซ้อนเกินไป
6. **Accessibility** - ทดสอบกับ screen readers
7. **Documentation** - บันทึกการเปลี่ยนแปลง
8. **Theme Consistency** - ใช้ CSS variables สำหรับสี
9. **Animation Performance** - ใช้ transform และ opacity
10. **Print Optimization** - ทดสอบการพิมพ์
