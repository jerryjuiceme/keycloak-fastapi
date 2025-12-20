<#import "template.ftl" as layout>
<@layout.registrationLayout; section>
    <#if section = "header">
        See you <span>soon!</span>
    <#elseif section = "form">
        <p>You have been successfully logged out.</p>
        <a href="${url.loginUrl}" class="btn btn-primary btn-block">Log In Again</a>
    </#if>
</@layout.registrationLayout>