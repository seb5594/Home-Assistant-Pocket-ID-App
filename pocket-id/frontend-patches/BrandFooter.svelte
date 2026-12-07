<footer class="pocket-id-ha-footer" aria-label="Pocket ID app information">
	<p>
		Application developed by
		<a href="https://github.com/seb5594" target="_blank" rel="noopener noreferrer">
			seb5594 (Sebastian Schmidt)
		</a>
	</p>
	<a
		class="support-button"
		href="https://paypal.me/seb5594"
		target="_blank"
		rel="noopener noreferrer"
	>
		Support my work ☕🍺
	</a>
	<p>Made with ♥ in Germany 🇩🇪</p>
	<p>
		<a href="https://github.com/seb5594/Home-Assistant-Hub" target="_blank" rel="noopener noreferrer">
			Home Assistant App made with ♥ in Germany 🇩🇪
		</a>
	</p>
</footer>

<style>
	.pocket-id-ha-footer {
		display: flex;
		flex-direction: column;
		align-items: center;
		gap: 0.35rem;
		width: 100%;
		padding: 1.5rem 1rem calc(1.5rem + env(safe-area-inset-bottom));
		color: color-mix(in srgb, currentColor 72%, transparent);
		font-size: 0.82rem;
		line-height: 1.45;
		text-align: center;
	}

	.pocket-id-ha-footer p {
		margin: 0;
	}

	.pocket-id-ha-footer a {
		color: inherit;
		text-decoration: underline;
		text-decoration-color: color-mix(in srgb, currentColor 42%, transparent);
		text-underline-offset: 0.16em;
	}

	.pocket-id-ha-footer a:hover,
	.pocket-id-ha-footer a:focus-visible {
		color: var(--primary, #03a9f4);
	}

	.pocket-id-ha-footer .support-button {
		margin: 0.2rem 0;
		padding: 0.55rem 1rem;
		border: 1px solid color-mix(in srgb, var(--primary, #03a9f4) 60%, transparent);
		border-radius: 999px;
		background: color-mix(in srgb, var(--primary, #03a9f4) 14%, transparent);
		font-weight: 650;
		text-decoration: none;
		transition: background-color 140ms ease, transform 140ms ease;
	}

	.pocket-id-ha-footer .support-button:hover {
		background: color-mix(in srgb, var(--primary, #03a9f4) 24%, transparent);
		transform: translateY(-1px);
	}

	@media (prefers-reduced-motion: reduce) {
		.pocket-id-ha-footer .support-button {
			transition: none;
		}
	}
</style>
