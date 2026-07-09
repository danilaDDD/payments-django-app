function setUp() {
    var form = document.getElementById('record-form');
    if (!form) {
        return;
    }

    var categoriesUrl = form.dataset.categoriesUrl;
    var subcategoriesUrl = form.dataset.subcategoriesUrl;
    var initialCategoryId = form.dataset.initialCategory;
    var initialSubcategoryId = form.dataset.initialSubcategory;

    var typeFilter = document.getElementById('id_type');
    var categorySelect = document.getElementById('id_category');
    var subcategorySelect = document.getElementById('id_subcategory');

    function resetSelect(select, placeholderText) {
        select.innerHTML = '';
        var placeholder = document.createElement('option');
        placeholder.value = '';
        placeholder.textContent = placeholderText;
        select.appendChild(placeholder);
    }

    function loadOptions(select, url, param, parentId, selectedId) {
        if (!parentId) {
            resetSelect(select, '---------');
            select.disabled = true;
            return Promise.resolve();
        }
        resetSelect(select, 'Загрузка...');
        select.disabled = true;
        return fetch(url + '?' + param + '=' + encodeURIComponent(parentId))
            .then(function (response) { return response.json(); })
            .then(function (data) {
                resetSelect(select, '---------');
                data.results.forEach(function (item) {
                    var option = document.createElement('option');
                    option.value = item.id;
                    option.textContent = item.name;
                    if (selectedId && String(item.id) === String(selectedId)) {
                        option.selected = true;
                    }
                    select.appendChild(option);
                });
                select.disabled = false;
            });
    }

    function loadSubcategories(categoryId, selectedId) {
        return loadOptions(subcategorySelect, subcategoriesUrl, 'category', categoryId, selectedId);
    }

    function loadCategories(typeId, selectedCategoryId, selectedSubcategoryId) {
        loadOptions(categorySelect, categoriesUrl, 'type', typeId, selectedCategoryId).then(function () {
            loadSubcategories(categorySelect.value, selectedSubcategoryId);
        });
    }

    typeFilter.addEventListener('change', function () {
        loadCategories(typeFilter.value, null, null);
    });
    categorySelect.addEventListener('change', function () {
        loadSubcategories(categorySelect.value, null);
    });

    loadCategories(typeFilter.value, initialCategoryId, initialSubcategoryId);
};

setUp();
