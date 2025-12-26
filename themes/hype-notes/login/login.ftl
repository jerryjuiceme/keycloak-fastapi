<#import "template.ftl" as layout>
<@layout.registrationLayout displayInfo=social.displayInfo; section>
    <#if section = "header">
        Hype <span>Notes</span>
    <#elseif section = "form">
        <div id="kc-form">
            <div id="kc-form-wrapper">
                <form id="kc-form-login" onsubmit="login.disabled = true; return true;" action="${url.loginAction}" method="post">
                    <div class="form-group">
                        <label for="username">Username or Email</label>
                        <input id="username" class="form-control" name="username" value="${(login.username!'')}" type="text" autofocus autocomplete="off" />
                    </div>

                    <div class="form-group">
                        <label for="password">Password</label>
                        <input id="password" class="form-control" name="password" type="password" autocomplete="off" />
                    </div>

                    <div id="kc-form-options">
                        <#if realm.rememberMe && !login.rememberMeAllowed??>
                            <div class="checkbox">
                                <label>
                                    <input id="rememberMe" name="rememberMe" type="checkbox" <#if login.rememberMe??>checked</#if>> Remember Me
                                </label>
                            </div>
                        </#if>
                    </div>

                    <div id="kc-form-buttons" class="form-group">
                        <input class="btn btn-primary btn-block btn-lg" name="login" id="kc-login" type="submit" value="Sign In"/>
                    </div>
                </form>
            </div>
        </div>
    <#elseif section = "info">
        <#if realm.password && realm.registrationAllowed && !registrationDisabled??>
            <div id="kc-registration">
                <span>New user? <a href="${url.registrationUrl}">Create an account</a></span>
            </div>
            <p class="register-text">
                Don't have an account? <a href="${url.registrationUrl}">Register</a>
            </p>
        </#if>
    </#if>
</@layout.registrationLayout>