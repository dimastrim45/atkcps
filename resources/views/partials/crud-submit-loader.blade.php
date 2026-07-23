<style>
    #crud-submit-loader[hidden] {
        display: none !important;
    }

    #crud-submit-loader {
        position: fixed;
        inset: 0;
        z-index: 9999;
        display: flex;
        align-items: center;
        justify-content: center;
        background: rgba(0, 0, 0, 0.45);
        cursor: wait;
    }

    .crud-submit-loader__panel {
        display: flex;
        align-items: center;
        min-width: 180px;
        padding: 18px 24px;
        border-radius: 8px;
        background: #fff;
        color: #343a40;
        font-weight: 600;
        box-shadow: 0 8px 24px rgba(0, 0, 0, 0.2);
    }

    .crud-submit-loader__spinner {
        width: 28px;
        height: 28px;
        margin-right: 12px;
        border: 4px solid #d9e5f5;
        border-top-color: #007bff;
        border-radius: 50%;
        animation: crud-submit-loader-spin 0.75s linear infinite;
    }

    body.crud-submit-loading {
        overflow: hidden;
    }

    @keyframes crud-submit-loader-spin {
        to {
            transform: rotate(360deg);
        }
    }

    @media (prefers-reduced-motion: reduce) {
        .crud-submit-loader__spinner {
            animation-duration: 1.5s;
        }
    }
</style>

<div id="crud-submit-loader" role="status" aria-live="assertive" aria-label="Processing form submission" hidden>
    <div class="crud-submit-loader__panel">
        <span class="crud-submit-loader__spinner" aria-hidden="true"></span>
        <span>Processing...</span>
    </div>
</div>

<script>
    (function () {
        var loader = document.getElementById('crud-submit-loader');
        var activeForm = null;

        if (!loader) {
            return;
        }

        function shouldShowCrudLoader(form) {
            if (!(form instanceof HTMLFormElement)) {
                return false;
            }

            if (form.dataset.submitLoader === 'off') {
                return false;
            }

            var target = (form.getAttribute('target') || '').toLowerCase();
            if (target && target !== '_self') {
                return false;
            }

            return (form.getAttribute('method') || 'GET').toUpperCase() !== 'GET';
        }

        function showCrudLoader(form) {
            if (!shouldShowCrudLoader(form) || !loader.hidden) {
                return;
            }

            activeForm = form;
            activeForm.setAttribute('aria-busy', 'true');
            loader.hidden = false;
            document.body.classList.add('crud-submit-loading');
        }

        function hideCrudLoader() {
            loader.hidden = true;
            document.body.classList.remove('crud-submit-loading');

            if (activeForm) {
                activeForm.removeAttribute('aria-busy');
                activeForm = null;
            }
        }

        document.addEventListener('submit', function (event) {
            if (!event.defaultPrevented) {
                showCrudLoader(event.target);
            }
        });

        var nativeSubmit = HTMLFormElement.prototype.submit;
        HTMLFormElement.prototype.submit = function () {
            showCrudLoader(this);
            return nativeSubmit.call(this);
        };

        window.addEventListener('pageshow', hideCrudLoader);
    })();
</script>
